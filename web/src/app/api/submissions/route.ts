import { NextResponse, type NextRequest } from "next/server";
import {
  VALORANT_RANKS,
  isValidClipWindow,
  isValidGdriveUrl,
  isValidYoutubeUrl,
} from "@/lib/constants";
import {
  createSupabaseServerClient,
  isSupabaseServerConfigured,
} from "@/lib/supabase/server";
import { isEmailInAdminAllowlist } from "@/lib/supabase/admin";
import type { SourceType } from "@/lib/types";

const ACTIVE_STATUSES = [
  "queued",
  "downloading",
  "extracting",
  "analyzing",
  "uploading",
];

export async function GET() {
  if (!isSupabaseServerConfigured()) {
    return NextResponse.json(
      { error: "Supabase environment variables are not configured yet." },
      { status: 503 }
    );
  }

  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { data: submissions, error } = await supabase
    .from("submissions")
    .select("*")
    .eq("user_id", user.id)
    .order("created_at", { ascending: false })
    .limit(25);

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  // Enrich queued items with live queue position via safe RPC
  const enriched = await Promise.all(
    (submissions || []).map(async (sub) => {
      if (sub.status === "queued") {
        const { data: pos } = await supabase.rpc("get_queue_position", {
          p_submission_id: sub.id,
        });
        return { ...sub, queue_position: typeof pos === "number" ? pos : null };
      }
      return sub;
    })
  );

  return NextResponse.json({ submissions: enriched });
}

export async function POST(request: NextRequest) {
  if (!isSupabaseServerConfigured()) {
    return NextResponse.json(
      { error: "Supabase is not configured on this server yet." },
      { status: 503 }
    );
  }

  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Please sign in to submit a VOD." }, { status: 401 });
  }

  let body: Record<string, unknown>;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON payload." }, { status: 400 });
  }

  const sourceType = String(body.source_type || "").trim() as SourceType;
  const sourceUrl = String(body.source_url || "").trim();
  const r2RawUploadKey = body.r2_raw_upload_key
    ? String(body.r2_raw_upload_key).trim()
    : null;
  const playerRank = String(body.player_rank || "Gold").trim();
  const agentHint =
    body.agent_hint && body.agent_hint !== "Auto-Detect from HUD"
      ? String(body.agent_hint).trim().slice(0, 40)
      : null;
  const mapHint =
    body.map_hint && body.map_hint !== "Auto-Detect from HUD"
      ? String(body.map_hint).trim().slice(0, 40)
      : null;
  const clipWindow = body.clip_window ? String(body.clip_window).trim() : null;
  const notes = body.notes ? String(body.notes).trim().slice(0, 600) : null;

  if (!["youtube", "gdrive", "r2_upload"].includes(sourceType)) {
    return NextResponse.json(
      { error: "source_type must be 'youtube', 'gdrive', or 'r2_upload'." },
      { status: 400 }
    );
  }

  if (
    !VALORANT_RANKS.includes(playerRank as (typeof VALORANT_RANKS)[number])
  ) {
    return NextResponse.json({ error: "Invalid Valorant rank selected." }, { status: 400 });
  }

  if (!isValidClipWindow(clipWindow)) {
    return NextResponse.json(
      {
        error:
          "Clip window must be MM:SS-MM:SS or HH:MM:SS-HH:MM:SS spanning 30s to 25m (e.g. 01:18:20-01:33:20).",
      },
      { status: 400 }
    );
  }

  if (sourceType === "youtube" && !isValidYoutubeUrl(sourceUrl)) {
    return NextResponse.json(
      { error: "Please enter a valid YouTube video or livestream URL." },
      { status: 400 }
    );
  }
  if (sourceType === "gdrive" && !isValidGdriveUrl(sourceUrl)) {
    return NextResponse.json(
      { error: "Please enter a valid Google Drive shared video link." },
      { status: 400 }
    );
  }
  if (sourceType === "r2_upload") {
    if (!r2RawUploadKey || !r2RawUploadKey.startsWith(`raw-uploads/${user.id}/`)) {
      return NextResponse.json(
        { error: "Invalid or unauthorized direct upload object key." },
        { status: 400 }
      );
    }
  }

  // Check profile role & quota (admins bypass rate limits)
  const { data: profile } = await supabase
    .from("profiles")
    .select("role, weekly_quota")
    .eq("id", user.id)
    .maybeSingle();

  const isAdmin =
    profile?.role === "admin" || isEmailInAdminAllowlist(user.email);
  const weeklyQuota = profile?.weekly_quota ?? 2;

  if (!isAdmin) {
    // Limit 1: Max 1 active submission in pipeline
    const { count: activeCount } = await supabase
      .from("submissions")
      .select("id", { count: "exact", head: true })
      .eq("user_id", user.id)
      .in("status", ACTIVE_STATUSES);

    if ((activeCount ?? 0) >= 1) {
      return NextResponse.json(
        {
          error:
            "You already have 1 active VOD in the coaching queue. Please wait for it to finish before submitting another.",
        },
        { status: 429 }
      );
    }

    // Limit 2: Max weeklyQuota (default 2) submissions in rolling 7 days
    const sevenDaysAgo = new Date(Date.now() - 7 * 24 * 3600 * 1000).toISOString();
    const { count: recentCount } = await supabase
      .from("submissions")
      .select("id", { count: "exact", head: true })
      .eq("user_id", user.id)
      .neq("status", "failed")
      .gte("created_at", sevenDaysAgo);

    if ((recentCount ?? 0) >= weeklyQuota) {
      return NextResponse.json(
        {
          error: `Weekly limit reached (${weeklyQuota} VOD reviews per rolling 7 days).`,
        },
        { status: 429 }
      );
    }
  }

  const { data: inserted, error: insertError } = await supabase
    .from("submissions")
    .insert({
      user_id: user.id,
      source_type: sourceType,
      source_url:
        sourceType === "r2_upload" ? `r2://${r2RawUploadKey}` : sourceUrl,
      r2_raw_upload_key: r2RawUploadKey,
      player_rank: playerRank,
      agent_hint: agentHint,
      map_hint: mapHint,
      clip_window: clipWindow,
      notes,
      status: "queued",
    })
    .select("*")
    .single();

  if (insertError) {
    return NextResponse.json({ error: insertError.message }, { status: 500 });
  }

  const { data: pos } = await supabase.rpc("get_queue_position", {
    p_submission_id: inserted.id,
  });

  return NextResponse.json(
    {
      submission: {
        ...inserted,
        queue_position: typeof pos === "number" ? pos : 1,
      },
    },
    { status: 201 }
  );
}
