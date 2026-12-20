import { redirect } from "next/navigation";
import { AdminClient } from "@/components/AdminClient";
import {
  createSupabaseAdminClient,
  isEmailInAdminAllowlist,
  isSupabaseAdminConfigured,
} from "@/lib/supabase/admin";
import {
  createSupabaseServerClient,
  isSupabaseServerConfigured,
} from "@/lib/supabase/server";
import type { SubmissionRow, WorkerHeartbeatRow } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function AdminPage() {
  if (!isSupabaseServerConfigured()) {
    return <AdminClient initialSubmissions={[]} heartbeats={[]} />;
  }

  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    redirect("/login?next=/admin");
  }

  const { data: profile } = await supabase
    .from("profiles")
    .select("role")
    .eq("id", user.id)
    .maybeSingle();

  const isAdmin =
    profile?.role === "admin" || isEmailInAdminAllowlist(user.email);

  if (!isAdmin) {
    redirect("/dashboard");
  }

  const db = isSupabaseAdminConfigured()
    ? createSupabaseAdminClient()
    : supabase;

  const [{ data: submissions }, { data: heartbeats }] = await Promise.all([
    db
      .from("submissions")
      .select("*")
      .order("created_at", { ascending: false })
      .limit(100),
    db
      .from("worker_heartbeats")
      .select("*")
      .order("last_seen_at", { ascending: false }),
  ]);

  return (
    <AdminClient
      initialSubmissions={(submissions || []) as SubmissionRow[]}
      heartbeats={(heartbeats || []) as WorkerHeartbeatRow[]}
    />
  );
}
