"use client";

import React, { Suspense, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { KeyRound, Loader2, Mail, ShieldCheck } from "lucide-react";
import {
  createSupabaseBrowserClient,
  isSupabaseBrowserConfigured,
} from "@/lib/supabase/client";

function CallbackErrorNotice() {
  const searchParams = useSearchParams();
  const callbackError = searchParams.get("error");
  if (!callbackError) return null;
  return (
    <div className="mb-4 rounded-lg border border-tactical-red/40 bg-tactical-red/15 p-3 text-xs text-rose-200">
      Authentication callback failed. Please try signing in again.
    </div>
  );
}

function LoginFormInner() {
  const router = useRouter();

  const [mode, setMode] = useState<"magic" | "password" | "signup">("magic");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const configured = isSupabaseBrowserConfigured();

  function getRedirectUrl() {
    const origin =
      typeof window !== "undefined"
        ? window.location.origin
        : process.env.NEXT_PUBLIC_APP_URL || "https://valorantvod.duvera.app";
    return `${origin}/auth/callback?next=/dashboard`;
  }

  async function handleOAuth(provider: "discord" | "google") {
    if (!configured) {
      setError("Supabase credentials are not configured yet (see web/.env.example).");
      return;
    }
    setLoading(true);
    setError(null);
    const supabase = createSupabaseBrowserClient();
    const { error: oauthErr } = await supabase.auth.signInWithOAuth({
      provider,
      options: {
        redirectTo: getRedirectUrl(),
      },
    });
    if (oauthErr) {
      setError(oauthErr.message);
      setLoading(false);
    }
  }

  async function handleEmailSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!configured) {
      setError("Supabase credentials are not configured yet (see web/.env.example).");
      return;
    }
    setLoading(true);
    setError(null);
    setMessage(null);
    const supabase = createSupabaseBrowserClient();

    if (mode === "magic") {
      const { error: otpErr } = await supabase.auth.signInWithOtp({
        email: email.trim(),
        options: {
          emailRedirectTo: getRedirectUrl(),
        },
      });
      if (otpErr) setError(otpErr.message);
      else setMessage("Check your inbox for your one-click sign-in link!");
      setLoading(false);
      return;
    }

    if (mode === "password") {
      const { error: signErr } = await supabase.auth.signInWithPassword({
        email: email.trim(),
        password,
      });
      if (signErr) {
        setError(signErr.message);
        setLoading(false);
      } else {
        router.push("/dashboard");
        router.refresh();
      }
      return;
    }

    // signup
    const { error: upErr } = await supabase.auth.signUp({
      email: email.trim(),
      password,
      options: {
        emailRedirectTo: getRedirectUrl(),
      },
    });
    if (upErr) setError(upErr.message);
    else
      setMessage(
        "Account created! Check your email to confirm your address (or sign in directly if email confirmation is disabled)."
      );
    setLoading(false);
  }

  return (
    <div className="mx-auto flex min-h-[calc(100vh-68px)] max-w-md flex-col justify-center px-5 py-12">
      <div className="rounded-2xl border border-tactical-border bg-tactical-surface p-6 shadow-2xl sm:p-8">
        <div className="mb-6 text-center">
          <span className="inline-block rounded bg-tactical-red px-2.5 py-0.5 text-xs font-extrabold uppercase tracking-wider text-white">
            Player Access
          </span>
          <h1 className="mt-2 text-2xl font-extrabold text-white">
            Sign In to Submit Your VOD
          </h1>
          <p className="mt-1 text-xs text-slate-400">
            Includes 2 full round-by-round AI VOD reviews per week, emailed
            directly to you when processed.
          </p>
        </div>

        {!configured && (
          <div className="mb-4 rounded-lg border border-tactical-amber/40 bg-tactical-amber/10 p-3 text-xs text-amber-200">
            <strong>Setup Preview Mode:</strong> Set{" "}
            <code className="font-mono">NEXT_PUBLIC_SUPABASE_URL</code> and{" "}
            <code className="font-mono">NEXT_PUBLIC_SUPABASE_ANON_KEY</code> in{" "}
            <code className="font-mono">web/.env.local</code> to activate live
            OAuth &amp; Magic Link login. Meanwhile, explore the{" "}
            <Link href="/demo" className="font-bold underline">
              Interactive Demo Report
            </Link>
            .
          </div>
        )}

        <Suspense fallback={null}>
          <CallbackErrorNotice />
        </Suspense>

        {error && (
          <div className="mb-4 rounded-lg border border-tactical-red/40 bg-tactical-red/15 p-3 text-xs text-rose-200">
            {error}
          </div>
        )}
        {message && (
          <div className="mb-4 rounded-lg border border-tactical-green/40 bg-tactical-green/15 p-3 text-xs text-emerald-200">
            {message}
          </div>
        )}

        {/* OAuth Providers */}
        <div className="space-y-2.5">
          <button
            type="button"
            disabled={loading}
            onClick={() => handleOAuth("discord")}
            className="flex w-full items-center justify-center gap-2.5 rounded-xl border border-[#5865F2]/50 bg-[#5865F2] px-4 py-2.5 text-sm font-bold text-white transition hover:bg-[#4752C4] disabled:opacity-50"
          >
            Continue with Discord
          </button>
          <button
            type="button"
            disabled={loading}
            onClick={() => handleOAuth("google")}
            className="flex w-full items-center justify-center gap-2.5 rounded-xl border border-tactical-borderStrong bg-tactical-elevated px-4 py-2.5 text-sm font-bold text-slate-100 transition hover:border-tactical-cyan disabled:opacity-50"
          >
            Continue with Google
          </button>
        </div>

        <div className="my-5 flex items-center gap-3 text-xs text-slate-500">
          <div className="h-px flex-1 bg-tactical-border" />
          <span>OR EMAIL</span>
          <div className="h-px flex-1 bg-tactical-border" />
        </div>

        {/* Email Mode Switcher */}
        <div className="mb-4 grid grid-cols-3 gap-1 rounded-lg border border-tactical-border bg-[#0B0F17] p-1 text-xs font-semibold">
          {(
            [
              ["magic", "Magic Link"],
              ["password", "Password"],
              ["signup", "Sign Up"],
            ] as const
          ).map(([m, label]) => (
            <button
              key={m}
              type="button"
              onClick={() => {
                setMode(m);
                setError(null);
                setMessage(null);
              }}
              className={`rounded-md py-1.5 transition ${
                mode === m
                  ? "bg-tactical-elevated text-tactical-cyan"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        <form onSubmit={handleEmailSubmit} className="space-y-3.5">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-300">
              Email Address
            </label>
            <div className="relative">
              <Mail className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full rounded-lg border border-tactical-border bg-tactical-elevated py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-tactical-cyan focus:outline-none"
              />
            </div>
          </div>

          {mode !== "magic" && (
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-300">
                Password
              </label>
              <div className="relative">
                <KeyRound className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                <input
                  type="password"
                  required
                  minLength={6}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-tactical-cyan focus:outline-none"
                />
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-tactical-red px-4 py-2.5 text-sm font-extrabold text-white transition hover:bg-[#ff5c69] disabled:opacity-50"
          >
            {loading && <Loader2 className="h-4 w-4 animate-spin" />}
            {mode === "magic"
              ? "Send Magic Sign-In Link"
              : mode === "password"
              ? "Sign In with Password"
              : "Create Player Account"}
          </button>
        </form>

        <div className="mt-5 flex items-center justify-center gap-1.5 text-center text-[11px] text-slate-500">
          <ShieldCheck className="h-3.5 w-3.5 text-tactical-green" />
          Private player clips are stored in Cloudflare R2 with 2-hour expiring
          URLs.
        </div>
      </div>
    </div>
  );
}

export default function LoginPage() {
  return <LoginFormInner />;
}
