import { NextResponse } from "next/server";
import { APP_URL } from "@/lib/constants";
import { isR2Configured } from "@/lib/r2";
import { isSupabaseServerConfigured } from "@/lib/supabase/server";

export async function GET() {
  return NextResponse.json({
    status: "ok",
    service: "valorant-vod-coach-web",
    canonical_url: APP_URL,
    supabase_configured: isSupabaseServerConfigured(),
    r2_configured: isR2Configured(),
    batch_interval_hours: 6,
    timestamp: new Date().toISOString(),
  });
}
