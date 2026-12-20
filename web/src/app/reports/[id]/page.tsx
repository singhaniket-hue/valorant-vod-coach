import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { ArrowLeft, Clock, AlertTriangle } from "lucide-react";
import { ReportViewer } from "@/components/ReportViewer";
import { getCoachClipsCatalog, getDemoCoachingBundle } from "@/lib/demo-fixture";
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

export const dynamic = "force-dynamic";

export default async function ProtectedReportPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  if (id === "demo") {
    const demo = getDemoCoachingBundle();
    return (
      <ReportViewer
        report={demo.report}
        bundledCoachClips={demo.bundledCoachClips}
        isDemo={true}
      />
    );
  }

  if (!isSupabaseServerConfigured()) {
    redirect("/demo");
  }

  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    redirect(`/login?next=/reports/${id}`);
  }

  const { data: profile } = await supabase
    .from("profiles")
    .select("role")
    .eq("id", user.id)
    .maybeSingle();

  const isAdmin =
    profile?.role === "admin" || isEmailInAdminAllowlist(user.email);

  const db =
    isAdmin && isSupabaseAdminConfigured()
      ? createSupabaseAdminClient()
      : supabase;

  const { data: submission } = await db
    .from("submissions")
    .select("*")
    .eq("id", id)
    .maybeSingle<SubmissionRow>();

  if (!submission) {
    notFound();
  }

  if (submission.user_id !== user.id && !isAdmin) {
    return (
      <main className="mx-auto max-w-xl px-5 py-20 text-center">
        <div className="rounded-2xl border border-tactical-red/40 bg-tactical-surface p-8">
          <AlertTriangle className="mx-auto mb-3 h-8 w-8 text-tactical-red" />
          <h1 className="text-xl font-extrabold text-white">Access Denied</h1>
          <p className="mt-2 text-sm text-slate-400">
            This VOD coaching report is private to the player who submitted it.
          </p>
          <Link
            href="/dashboard"
            className="mt-5 inline-flex items-center gap-1.5 rounded-lg bg-tactical-elevated px-4 py-2 text-xs font-bold text-tactical-cyan"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Return to My Dashboard
          </Link>
        </div>
      </main>
    );
  }

  if (submission.status !== "completed" || !submission.report_json) {
    return (
      <main className="mx-auto max-w-xl px-5 py-20 text-center">
        <div className="rounded-2xl border border-tactical-border bg-tactical-surface p-8">
          <Clock className="mx-auto mb-3 h-8 w-8 text-tactical-cyan" />
          <h1 className="text-xl font-extrabold text-white">
            VOD Review Status: {submission.status.toUpperCase()}
          </h1>
          <p className="mt-2 text-sm text-slate-300">
            {submission.status === "failed"
              ? submission.error_message ||
                "Processing encountered an error. Check your video visibility or ask an admin to retry."
              : "Your VOD is currently in the automated 6-hour coaching pipeline. You will receive an email as soon as the interactive report is ready."}
          </p>
          <Link
            href="/dashboard"
            className="mt-5 inline-flex items-center gap-1.5 rounded-lg border border-tactical-border bg-tactical-elevated px-4 py-2 text-xs font-bold text-tactical-cyan"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Back to Player Dashboard
          </Link>
        </div>
      </main>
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

  return (
    <ReportViewer
      report={report}
      bundledCoachClips={bundledCoachClips}
      htmlDownloadUrl={htmlDownloadUrl}
      isDemo={false}
    />
  );
}
