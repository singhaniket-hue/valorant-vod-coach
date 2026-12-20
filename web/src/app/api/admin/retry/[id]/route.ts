import { NextResponse, type NextRequest } from "next/server";
import {
  createSupabaseAdminClient,
  isEmailInAdminAllowlist,
  isSupabaseAdminConfigured,
} from "@/lib/supabase/admin";
import {
  createSupabaseServerClient,
  isSupabaseServerConfigured,
} from "@/lib/supabase/server";

export async function POST(
  _request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params;

  if (!isSupabaseServerConfigured() || !isSupabaseAdminConfigured()) {
    return NextResponse.json(
      { error: "Supabase service role credentials are not configured." },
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

  if (!isAdmin) {
    return NextResponse.json({ error: "Forbidden — admin access required." }, { status: 403 });
  }

  const adminDb = createSupabaseAdminClient();
  const { data: updated, error } = await adminDb
    .from("submissions")
    .update({
      status: "queued",
      error_message: null,
      worker_id: null,
      started_at: null,
      completed_at: null,
      attempt_count: 0,
    })
    .eq("id", id)
    .select("*")
    .single();

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  return NextResponse.json({ submission: updated });
}
