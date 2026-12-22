import Link from "next/link";
import {
  ArrowRight,
  Clock,
  Crosshair,
  Film,
  Layers,
  PlaySquare,
  ShieldCheck,
  Target,
} from "lucide-react";

const COACH_ROSTER = [
  "Woohoojin",
  "zasko III",
  "CHARLATAN",
  "w0rthyTV",
  "Dopai",
  "Slayerkey",
  "OD26",
  "Konpeki",
];

export default function LandingPage() {
  return (
    <main className="bg-tactical-bg text-slate-100">
      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-tactical-border bg-gradient-to-b from-[#11192A] via-tactical-bg to-tactical-bg">
        <div className="mx-auto grid max-w-7xl grid-cols-1 items-center gap-12 px-5 py-16 lg:grid-cols-12 lg:py-24">
          <div className="space-y-6 lg:col-span-6">
            <div className="inline-flex flex-wrap items-center gap-2 rounded-full border border-tactical-cyan/35 bg-tactical-cyan/10 px-3.5 py-1 text-xs font-bold text-tactical-cyan">
              <span>2026 Patch 13.11 Meta</span>
              <span className="text-slate-500">•</span>
              <span>Automated 6-Hour Batch VOD Reviews</span>
            </div>

            <h1 className="text-3xl font-extrabold leading-tight tracking-tight text-white sm:text-5xl">
              Stop Guessing Why You Lost the Gunfight.{" "}
              <span className="text-tactical-red">See It Frame-by-Frame.</span>
            </h1>

            <p className="text-base leading-relaxed text-slate-300 sm:text-lg">
              Submit a YouTube link, Google Drive recording, or direct MP4 clip.
              Our deterministic CV + Radiant AI pipeline extracts every round&apos;s
              Buy HUD, minimap trajectory, and 4-FPS gunfight filmstrip—delivering
              an interactive dashboard with{" "}
              <strong className="text-white">
                Telestrator &ldquo;Actual vs. High-Elo Expected&rdquo; overlays
              </strong>
              , <strong className="text-white">0.5x tactical slow-mo</strong>, and{" "}
              <strong className="text-white">matched video drills</strong> across
              Valorant&apos;s top 8 coaches.
            </p>

            <div className="flex flex-wrap items-center gap-3.5 pt-2">
              <Link
                href="/login"
                className="inline-flex items-center gap-2 rounded-xl bg-tactical-red px-6 py-3.5 text-sm font-extrabold uppercase tracking-wide text-white shadow-lg shadow-tactical-red/20 transition hover:bg-[#ff5c69]"
              >
                Sign In &amp; Submit Gameplay
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                href="/demo"
                className="inline-flex items-center gap-2 rounded-xl border border-tactical-cyan/50 bg-tactical-elevated px-5 py-3.5 text-sm font-bold text-tactical-cyan transition hover:bg-tactical-cyan/10"
              >
                <PlaySquare className="h-4 w-4" />
                Explore Live 9-Round Demo
              </Link>
            </div>

            <div className="flex flex-wrap items-center gap-4 pt-2 text-xs text-slate-400">
              <span className="inline-flex items-center gap-1.5">
                <Clock className="h-3.5 w-3.5 text-tactical-amber" />
                Processed every 6 hours + instant email notification
              </span>
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck className="h-3.5 w-3.5 text-tactical-green" />
                Private R2 presigned clips (2 free VODs / week)
              </span>
            </div>
          </div>

          {/* Live Telestrator Preview Card */}
          <div className="lg:col-span-6">
            <div className="overflow-hidden rounded-2xl border border-tactical-borderStrong bg-tactical-surface shadow-2xl">
              <div className="flex items-center justify-between border-b border-tactical-border bg-[#0E1420] px-4 py-2.5 text-xs">
                <span className="font-mono font-bold text-tactical-cyan">
                  LIVE TELESTRATOR OVERLAY · CORRODE A-SITE STAIRS
                </span>
                <span className="rounded bg-tactical-red/20 px-2 py-0.5 font-mono font-bold text-rose-300">
                  1.53° Blue Move Error
                </span>
              </div>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/demo-assets/annotated/r04_m02_annotated.png"
                alt="Telestrator freeze-frame comparing Actual low stair pre-aim vs High-Elo Expected 188cm head level"
                className="w-full object-cover"
              />
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-tactical-border bg-tactical-elevated px-4 py-3 text-xs text-slate-300">
                <span>
                  Actual reticle (Red) vs. Radiant 188cm head pre-aim (Green) +
                  HUD Shooting Error audit
                </span>
                <Link
                  href="/demo"
                  className="font-bold text-tactical-cyan hover:underline"
                >
                  Open full interactive report →
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Feature Pillars */}
      <section className="mx-auto max-w-7xl px-5 py-16">
        <div className="mb-10 text-center">
          <h2 className="text-2xl font-extrabold text-white sm:text-3xl">
            Deterministic Eyes + Radiant Coach Brain
          </h2>
          <p className="mx-auto mt-2 max-w-2xl text-sm text-slate-400">
            Zero generic filler advice. Every critique is anchored to exact
            timestamps, HUD economy math, Shooting Error Graph bars, and
            rank-calibrated priorities.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
          {[
            {
              icon: Crosshair,
              accent: "text-tactical-red",
              title: "Telestrator Freeze-Frames",
              desc: "Exact pixel vectors comparing where your reticle sat on contact vs. 188cm head-level & wide corner offset.",
            },
            {
              icon: Film,
              accent: "text-tactical-cyan",
              title: "1.0x & 0.5x Slow-Mo Clips",
              desc: "Every key duel, whiff, trade, and smoke stall sliced into side-by-side HTML5 clips with 0.5x slow-motion replay.",
            },
            {
              icon: Layers,
              accent: "text-tactical-green",
              title: "2026 Patch 13.11 Economy",
              desc: "Audits Regen Shield carryovers, 3,550 vs. 3,900 rifle floors, Outlaw/Warden/Bandit counter-buys, and ult holds.",
            },
            {
              icon: Target,
              accent: "text-tactical-amber",
              title: "Rank-Calibrated Drills",
              desc: "Caps your focus to your top 2–3 round-costing leaks and pairs each with a daily drill + embedded coach demo MP4.",
            },
          ].map((feat) => (
            <div
              key={feat.title}
              className="rounded-xl border border-tactical-border bg-tactical-surface p-5"
            >
              <feat.icon className={`mb-3 h-7 w-7 ${feat.accent}`} />
              <h3 className="mb-1.5 text-base font-bold text-white">
                {feat.title}
              </h3>
              <p className="text-xs leading-relaxed text-slate-400">
                {feat.desc}
              </p>
            </div>
          ))}
        </div>

        {/* 8-Coach Knowledge & Clip Vault Strip */}
        <div className="mt-12 rounded-2xl border border-tactical-border bg-tactical-surface p-6 text-center">
          <p className="text-xs font-bold uppercase tracking-widest text-tactical-cyan">
            Synthesized Ontology &amp; Surgical Drill Clips Across 8 Coaches
          </p>
          <div className="mt-4 flex flex-wrap items-center justify-center gap-2.5">
            {COACH_ROSTER.map((coach) => (
              <span
                key={coach}
                className="rounded-lg border border-tactical-border bg-tactical-elevated px-3.5 py-1.5 text-xs font-bold text-slate-200"
              >
                {coach}
              </span>
            ))}
          </div>
        </div>
      </section>

      <footer className="border-t border-tactical-border bg-[#080B11] py-8 text-center text-xs text-slate-500">
        <div className="mx-auto max-w-7xl px-5">
          valorantvod.duvera.app · Deterministic Valorant VOD Coaching Platform ·
          Not affiliated with Riot Games.
          <Link href="/privacy" className="ml-3 text-tactical-cyan underline">Privacy</Link>
        </div>
      </footer>
    </main>
  );
}
