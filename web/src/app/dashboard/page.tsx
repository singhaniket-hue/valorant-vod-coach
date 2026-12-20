import { redirect } from "next/navigation";
import { DashboardClient } from "@/components/DashboardClient";
import { isEmailInAdminAllowlist } from "@/lib/supabase/admin";
import {
  createSupabaseServerClient,
  isSupabaseServerConfigured,
} from "@/lib/supabase/server";
import type { SubmissionRow } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  if (!isSupabaseServerConfigured()) {
    return (
      <DashboardClient
        initialSubmissions={[]}
        userEmail="local-setup-preview@duvera.app"
        defaultRank="Gold"
        weeklyQuota={2}
        isAdmin={false}
      />
    );
  }

  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    redirect("/login");
  }

  const { data: profile } = await supabase
    .from("profiles")
    .select("role, default_rank, weekly_quota")
    .eq("id", user.id)
    .maybeSingle();

  const isAdmin =
    profile?.role === "admin" || isEmailInAdminAllowlist(user.email);

  const { data: submissions } = await supabase
    .from("submissions")
    .select("*")
    .eq("user_id", user.id)
    .order("created_at", { ascending: false })
    .limit(25);

  const enriched: SubmissionRow[] = await Promise.all(
    ((submissions || []) as SubmissionRow[]).map(async (sub) => {
      if (sub.status === "queued") {
        const { data: pos } = await supabase.rpc("get_queue_position", {
          p_submission_id: sub.id,
        });
        return { ...sub, queue_position: typeof pos === "number" ? pos : null };
      }
      return sub;
    })
  );

  return (
    <DashboardClient
      initialSubmissions={enriched}
      userEmail={user.email || "Signed-in Player"}
      defaultRank={profile?.default_rank || "Gold"}
      weeklyQuota={profile?.weekly_quota ?? 2}
      isAdmin={isAdmin}
    />
  );
}
