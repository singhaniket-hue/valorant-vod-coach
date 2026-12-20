import { NextResponse, type NextRequest } from "next/server";
import {
  ALLOWED_VIDEO_CONTENT_TYPES,
  MAX_DIRECT_UPLOAD_BYTES,
} from "@/lib/constants";
import { isR2Configured, presignR2PutUrl } from "@/lib/r2";
import { isEmailInAdminAllowlist } from "@/lib/supabase/admin";
import {
  createSupabaseServerClient,
  isSupabaseServerConfigured,
} from "@/lib/supabase/server";

const ACTIVE_STATUSES = [
  "queued",
  "downloading",
  "extracting",
  "analyzing",
  "uploading",
];

export async function POST(request: NextRequest) {
  if (!isSupabaseServerConfigured() || !isR2Configured()) {
    return NextResponse.json(
      { error: "Direct R2 uploads are not configured on this server yet." },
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

  let body: { filename?: string; contentType?: string; sizeBytes?: number };
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON payload." }, { status: 400 });
  }

  const filename = String(body.filename || "gameplay.mp4").trim();
  const contentType = String(body.contentType || "").trim().toLowerCase();
  const sizeBytes = Number(body.sizeBytes || 0);

  if (
    !ALLOWED_VIDEO_CONTENT_TYPES.includes(
      contentType as (typeof ALLOWED_VIDEO_CONTENT_TYPES)[number]
    )
  ) {
    return NextResponse.json(
      {
        error: `Unsupported video Content-Type '${contentType}'. Use MP4, MKV, MOV, or WebM.`,
      },
      { status: 400 }
    );
  }

  if (!Number.isFinite(sizeBytes) || sizeBytes <= 0 || sizeBytes > MAX_DIRECT_UPLOAD_BYTES) {
    return NextResponse.json(
      { error: "Direct video upload must be between 1 KB and 500 MB." },
      { status: 400 }
    );
  }

  // Enforce submission quota before issuing R2 write URL
  const { data: profile } = await supabase
    .from("profiles")
    .select("role, weekly_quota")
    .eq("id", user.id)
    .maybeSingle();

  const isAdmin =
    profile?.role === "admin" || isEmailInAdminAllowlist(user.email);
  const weeklyQuota = profile?.weekly_quota ?? 2;

  if (!isAdmin) {
    const { count: activeCount } = await supabase
      .from("submissions")
      .select("id", { count: "exact", head: true })
      .eq("user_id", user.id)
      .in("status", ACTIVE_STATUSES);

    if ((activeCount ?? 0) >= 1) {
      return NextResponse.json(
        { error: "You already have an active submission in the queue." },
        { status: 429 }
      );
    }

    const sevenDaysAgo = new Date(Date.now() - 7 * 24 * 3600 * 1000).toISOString();
    const { count: recentCount } = await supabase
      .from("submissions")
      .select("id", { count: "exact", head: true })
      .eq("user_id", user.id)
      .neq("status", "failed")
      .gte("created_at", sevenDaysAgo);

    if ((recentCount ?? 0) >= weeklyQuota) {
      return NextResponse.json(
        { error: `Weekly quota (${weeklyQuota} reviews / 7 days) reached.` },
        { status: 429 }
      );
    }
  }

  const safeName = filename
    .replace(/[^a-zA-Z0-9._-]/g, "_")
    .slice(-80);
  const objectKey = `raw-uploads/${user.id}/${Date.now()}_${safeName}`;

  const uploadUrl = await presignR2PutUrl({
    objectKey,
    contentType,
    expiresInSeconds: 900, // 15 minutes
  });

  return NextResponse.json({
    uploadUrl,
    objectKey,
    expiresInSeconds: 900,
    maxBytes: MAX_DIRECT_UPLOAD_BYTES,
  });
}
