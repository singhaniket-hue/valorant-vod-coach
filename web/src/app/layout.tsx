import type { Metadata } from "next";
import "./globals.css";
import { Navbar } from "@/components/Navbar";
import { APP_URL } from "@/lib/constants";
import { isEmailInAdminAllowlist } from "@/lib/supabase/admin";
import {
  createSupabaseServerClient,
  isSupabaseServerConfigured,
} from "@/lib/supabase/server";

export const metadata: Metadata = {
  metadataBase: new URL(APP_URL),
  title: {
    default: "Valorant AI VOD Coach — Radiant-Level VOD & Telestrator Reviews",
    template: "%s | Valorant AI VOD Coach",
  },
  description:
    "Submit your Valorant VOD for round-by-round 2026 meta coaching, telestrator freeze-frame overlays, and matched video drills from 8 top coaches.",
  openGraph: {
    title: "Valorant AI VOD Coach — valorantvod.duvera.app",
    description:
      "Round-by-round Valorant VOD reviews with telestrator overlays, Shooting Error & economy audits, and matched coach video drills.",
    url: APP_URL,
    siteName: "Valorant AI VOD Coach",
    type: "website",
  },
};

export default async function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  let userEmail: string | null = null;
  let isAdmin = false;

  if (isSupabaseServerConfigured()) {
    try {
      const supabase = await createSupabaseServerClient();
      const {
        data: { user },
      } = await supabase.auth.getUser();
      if (user) {
        userEmail = user.email ?? "Signed In";
        const { data: profile } = await supabase
          .from("profiles")
          .select("role")
          .eq("id", user.id)
          .maybeSingle();
        isAdmin =
          profile?.role === "admin" || isEmailInAdminAllowlist(user.email);
      }
    } catch {
      // Non-fatal during static/unconfigured build
    }
  }

  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-tactical-bg font-sans text-slate-100 antialiased">
        <Navbar userEmail={userEmail} isAdmin={isAdmin} />
        {children}
      </body>
    </html>
  );
}
