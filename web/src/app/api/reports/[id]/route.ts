import { NextResponse, type NextRequest } from "next/server";
import { getDemoCoachingBundle, getCoachClipsCatalog } from "@/lib/demo-fixture";
import { hydrateReportMediaUrls, presignR2GetUrl } from "@/lib/r2";
import {
  createSupabaseAdminClient,
  isEmailInAdminAllowlist,
  isSupabaseAdminConfigured,
} from "@/lib/supabase/admin";
import {
  createSupabaseServerClient,
  isSupabaseServerConfigured,
} from "@/lib/supabase/server";
import type { SubmissionRow } from "@/lib/types";

export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params;

  if (id === "demo") {
    const demo = getDemoCoachingBundle();
    return NextResponse.json({
      id: "demo",
      status: "completed",
      report: demo.report,
      bundledCoachClips: demo.bundledCoachClips,
      htmlDownloadUrl: null,
      isDemo: true,
    });
  }

  if (!isSupabaseServerConfigured()) {
    return NextResponse.json(
      { error: "Supabase is not configured on this server." },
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

  const { data: profile } = await supabase
    .from("profiles")
    .select("role")
    .eq("id", user.id)
    .maybeSingle();

  const isAdmin =
    profile?.role === "admin" || isEmailInAdminAllowlist(user.email);

  // Use admin client if email-allowlisted admin views another user's submission
  const db = isAdmin && isSupabaseAdminConfigured()
    ? createSupabaseAdminClient()
    : supabase;

  const { data: submission, error } = await db
    .from("submissions")
    .select("*")
    .eq("id", id)
    .maybeSingle<SubmissionRow>();

  if (error || !submission) {
    return NextResponse.json({ error: "Report not found." }, { status: 404 });
  }

  if (submission.user_id !== user.id && !isAdmin) {
    return NextResponse.json({ error: "Forbidden" }, { status: 403 });
  }

  if (submission.status !== "completed" || !submission.report_json) {
    return NextResponse.json(
      {
        id: submission.id,
        status: submission.status,
        error_message: submission.error_message,
        report: null,
      },
      { status: 202 }
    );
  }

  const catalog = getCoachClipsCatalog();
  const { report, bundledCoachClips } = await hydrateReportMediaUrls(
    submission.report_json,
    catalog
  );

  const htmlDownloadUrl = submission.html_export_r2_key
    ? await presignR2GetUrl(submission.html_export_r2_key, 7200)
    : null;

  return NextResponse.json({
    id: submission.id,
    status: submission.status,
    completed_at: submission.completed_at,
    report,
    bundledCoachClips,
    htmlDownloadUrl,
    isDemo: false,
  });
}
