"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Crosshair, LayoutDashboard, LogOut, PlaySquare, ShieldAlert } from "lucide-react";
import { createSupabaseBrowserClient, isSupabaseBrowserConfigured } from "@/lib/supabase/client";

interface NavbarProps {
  userEmail?: string | null;
  isAdmin?: boolean;
}

export function Navbar({ userEmail, isAdmin }: NavbarProps) {
  const router = useRouter();

  async function handleSignOut() {
    if (isSupabaseBrowserConfigured()) {
      const supabase = createSupabaseBrowserClient();
      await supabase.auth.signOut();
    }
    router.push("/");
    router.refresh();
  }

  return (
    <header className="sticky top-0 z-50 border-b border-tactical-border bg-[#0E1420]/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-3.5">
        <Link href="/" className="flex items-center gap-3 group">
          <span className="inline-flex items-center gap-1.5 rounded bg-tactical-red px-2.5 py-1 text-xs font-extrabold uppercase tracking-wider text-white shadow-sm">
            <Crosshair className="h-3.5 w-3.5" />
            VOD Coach
          </span>
          <span className="text-base font-bold tracking-tight text-slate-100 group-hover:text-white">
            valorantvod<span className="text-tactical-cyan">.duvera.app</span>
          </span>
        </Link>

        <nav className="flex flex-wrap items-center gap-2.5 text-sm font-semibold">
          <Link
            href="/demo"
            className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-1.5 text-slate-200 transition hover:border-tactical-cyan hover:text-tactical-cyan"
          >
            <PlaySquare className="h-4 w-4 text-tactical-cyan" />
            Live Demo Report
          </Link>

          {userEmail ? (
            <>
              <Link
                href="/dashboard"
                className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-1.5 text-slate-100 transition hover:border-tactical-green hover:text-tactical-green"
              >
                <LayoutDashboard className="h-4 w-4" />
                Dashboard
              </Link>
              {isAdmin && (
                <Link
                  href="/admin"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-amber/40 bg-tactical-amber/10 px-3 py-1.5 text-amber-300 transition hover:border-tactical-amber"
                >
                  <ShieldAlert className="h-4 w-4" />
                  Admin Queue
                </Link>
              )}
              <button
                onClick={handleSignOut}
                title={`Signed in as ${userEmail}`}
                className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-border px-3 py-1.5 text-slate-400 transition hover:border-tactical-red hover:text-tactical-red"
              >
                <LogOut className="h-4 w-4" />
                Sign Out
              </button>
            </>
          ) : (
            <Link
              href="/login"
              className="inline-flex items-center gap-1.5 rounded-lg bg-tactical-red px-4 py-1.5 text-white shadow transition hover:bg-[#ff5b68]"
            >
              Sign In / Submit VOD
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
