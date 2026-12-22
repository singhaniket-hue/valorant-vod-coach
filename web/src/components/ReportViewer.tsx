"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import {
  CheckCircle2,
  Download,
  ExternalLink,
  Maximize2,
  Play,
  Search,
  Sparkles,
  Target,
  X,
} from "lucide-react";
import { formatTimestamp } from "@/lib/constants";
import type {
  CategoryScores,
  CoachClipMeta,
  CoachingReport,
  Polarity,
  ReportMoment,
} from "@/lib/types";

interface ReportViewerProps {
  report: CoachingReport;
  bundledCoachClips: CoachClipMeta[];
  htmlDownloadUrl?: string | null;
  isDemo?: boolean;
}

type ActiveTab = "overview" | "rounds" | "practice" | "vault";
type MediaPane = "clip" | "slowmo" | "annotated";

const PILLAR_DEFS: Array<{ key: keyof CategoryScores; short: string; label: string }> = [
  { key: "aim_hygiene", short: "Aim", label: "Aim & Gunfight Hygiene" },
  { key: "movement_peeking", short: "Move", label: "Movement & Peeking" },
  { key: "positioning_angles", short: "Angles", label: "Positioning & Angle Geometry" },
  { key: "utility_usage", short: "Utility", label: "Utility & Status Timing" },
  { key: "teamplay_macro", short: "Macro", label: "Teamplay, Trades & Macro" },
  { key: "economy_decisions", short: "Econ", label: "2026 Economy & Buy Audits" },
];

function RadarChartSvg({ scores }: { scores: CategoryScores }) {
  const size = 216;
  const cx = size / 2;
  const cy = size / 2;
  const rMax = 72;

  function polar(idx: number, val: number): [number, number] {
    const ang = -Math.PI / 2 + idx * ((2 * Math.PI) / PILLAR_DEFS.length);
    const rad = rMax * Math.max(0.06, Math.min(1, val / 10));
    return [cx + rad * Math.cos(ang), cy + rad * Math.sin(ang)];
  }

  const dataPts = PILLAR_DEFS.map((p, i) => polar(i, Number(scores[p.key] ?? 5)));
  const dataPolygon = dataPts.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");

  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="shrink-0">
      {[2.5, 5.0, 7.5, 10.0].map((ring) => {
        const pts = PILLAR_DEFS.map((_, i) => polar(i, ring))
          .map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`)
          .join(" ");
        return (
          <polygon
            key={ring}
            points={pts}
            fill="none"
            stroke="#25324A"
            strokeWidth="1"
          />
        );
      })}
      {PILLAR_DEFS.map((p, i) => {
        const [ex, ey] = polar(i, 10);
        const [lx, ly] = polar(i, 12.7);
        return (
          <g key={p.key}>
            <line
              x1={cx}
              y1={cy}
              x2={ex}
              y2={ey}
              stroke="#25324A"
              strokeWidth="1"
            />
            <text
              x={lx}
              y={ly + 4}
              fill="#94A3B8"
              fontSize="11"
              fontWeight="600"
              textAnchor="middle"
            >
              {p.short}
            </text>
          </g>
        );
      })}
      <polygon
        points={dataPolygon}
        fill="rgba(56, 189, 248, 0.24)"
        stroke="#38BDF8"
        strokeWidth="2.2"
      />
      {dataPts.map(([x, y], idx) => (
        <circle
          key={idx}
          cx={x}
          cy={y}
          r="3.6"
          fill="#10B981"
          stroke="#0B0F17"
          strokeWidth="1.2"
        />
      ))}
    </svg>
  );
}

function MomentCard({
  moment,
  onOpenLightbox,
}: {
  moment: ReportMoment;
  onOpenLightbox: (src: string, caption: string) => void;
}) {
  const [pane, setPane] = useState<MediaPane>(
    moment.player_clip_url ? "clip" : moment.annotated_frame_url ? "annotated" : "clip"
  );
  const [playbackRate, setPlaybackRate] = useState<number>(1.0);
  const videoRef = useRef<HTMLVideoElement | null>(null);

  function handleSpeedChange(rate: number) {
    setPlaybackRate(rate);
    if (videoRef.current) {
      videoRef.current.playbackRate = rate;
    }
  }

  const borderAccent =
    moment.polarity === "mistake"
      ? "border-l-tactical-red"
      : moment.polarity === "good_play"
      ? "border-l-tactical-green"
      : "border-l-tactical-amber";

  const polarityBadge =
    moment.polarity === "mistake"
      ? "bg-tactical-red/15 border-tactical-red/40 text-rose-300"
      : moment.polarity === "good_play"
      ? "bg-tactical-green/15 border-tactical-green/40 text-emerald-300"
      : "bg-tactical-amber/15 border-tactical-amber/40 text-amber-300";

  return (
    <div
      className={`grid grid-cols-1 gap-5 rounded-xl border border-tactical-border border-l-4 ${borderAccent} bg-tactical-elevated p-4 lg:grid-cols-12`}
    >
      {/* Left Column: Visual Evidence */}
      <div className="flex flex-col gap-2.5 lg:col-span-6">
        <div className="flex flex-wrap gap-1.5">
          <button
            type="button"
            onClick={() => setPane("clip")}
            className={`rounded-md border px-2.5 py-1 text-xs font-semibold transition ${
              pane === "clip"
                ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                : "border-tactical-border bg-[#0E1420] text-slate-400 hover:text-slate-200"
            }`}
          >
            Gameplay Clip (1.0x)
          </button>
          {moment.slowmo_clip_url && (
            <button
              type="button"
              onClick={() => setPane("slowmo")}
              className={`rounded-md border px-2.5 py-1 text-xs font-semibold transition ${
                pane === "slowmo"
                  ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                  : "border-tactical-border bg-[#0E1420] text-slate-400 hover:text-slate-200"
              }`}
            >
              0.5x Tactical Slow-Mo
            </button>
          )}
          {moment.annotated_frame_url && (
            <button
              type="button"
              onClick={() => setPane("annotated")}
              className={`rounded-md border px-2.5 py-1 text-xs font-semibold transition ${
                pane === "annotated"
                  ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                  : "border-tactical-border bg-[#0E1420] text-slate-400 hover:text-slate-200"
              }`}
            >
              Telestrator Freeze-Frame
            </button>
          )}
        </div>

        <div className="relative overflow-hidden rounded-lg border border-tactical-border bg-[#05070B]">
          {pane === "clip" && moment.player_clip_url && (
            <video
              ref={videoRef}
              controls
              preload="metadata"
              src={moment.player_clip_url}
              className="max-h-[340px] w-full object-contain"
            />
          )}
          {pane === "slowmo" && moment.slowmo_clip_url && (
            <video
              controls
              preload="metadata"
              src={moment.slowmo_clip_url}
              className="max-h-[340px] w-full object-contain"
            />
          )}
          {pane === "annotated" && moment.annotated_frame_url && (
            <div className="group relative cursor-zoom-in">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={moment.annotated_frame_url}
                alt={moment.headline}
                onClick={() =>
                  onOpenLightbox(moment.annotated_frame_url!, moment.headline)
                }
                className="max-h-[340px] w-full object-contain"
              />
              <button
                type="button"
                onClick={() =>
                  onOpenLightbox(moment.annotated_frame_url!, moment.headline)
                }
                className="absolute bottom-2.5 right-2.5 inline-flex items-center gap-1 rounded-md border border-tactical-cyan/50 bg-[#0B0F17]/90 px-2.5 py-1 text-xs font-semibold text-tactical-cyan opacity-90 transition hover:opacity-100"
              >
                <Maximize2 className="h-3.5 w-3.5" />
                Expand Lightbox
              </button>
            </div>
          )}
        </div>

        <div className="flex items-center justify-between text-xs text-slate-400">
          <span>
            {moment.annotated_frame_url
              ? "Tip: Toggle Telestrator tab to compare Actual vs. Radiant Expected"
              : `Timestamp: ${formatTimestamp(moment.timestamp_sec)}`}
          </span>
          {pane === "clip" && (
            <div className="flex items-center gap-1">
              <span className="mr-1 text-[11px] text-slate-500">Speed:</span>
              {[1.0, 0.5].map((rate) => (
                <button
                  key={rate}
                  type="button"
                  onClick={() => handleSpeedChange(rate)}
                  className={`rounded border px-2 py-0.5 font-mono text-[11px] ${
                    playbackRate === rate
                      ? "border-tactical-amber text-amber-300"
                      : "border-tactical-border bg-[#0E1420] text-slate-400"
                  }`}
                >
                  {rate.toFixed(1)}x
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Right Column: Expert Breakdown */}
      <div className="flex flex-col gap-2.5 lg:col-span-6">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="rounded border border-tactical-borderStrong bg-[#0B0F17] px-2 py-0.5 font-mono text-xs font-bold text-slate-100">
            {formatTimestamp(moment.timestamp_sec)}
          </span>
          <span
            className={`rounded border px-2 py-0.5 text-xs font-bold uppercase ${polarityBadge}`}
          >
            {moment.polarity.replace("_", " ")}
          </span>
          {moment.mistake_id && (
            <span className="rounded border border-tactical-red/40 bg-tactical-red/15 px-2 py-0.5 font-mono text-xs font-semibold text-rose-300">
              {moment.mistake_id}
            </span>
          )}
          <span className="rounded border border-tactical-border bg-tactical-surface px-2 py-0.5 text-xs font-medium text-slate-300">
            {moment.category}
          </span>
        </div>

        <h4 className="text-base font-bold text-white">{moment.headline}</h4>

        <div className="flex flex-col gap-2 text-sm">
          <div className="rounded-lg border border-tactical-border bg-[#0B0F17]/60 p-2.5">
            <span className="mb-0.5 block text-[11px] font-bold uppercase tracking-wider text-slate-400">
              What Happened
            </span>
            <p className="text-slate-200">{moment.what_happened}</p>
          </div>
          <div className="rounded-lg border border-tactical-border bg-[#0B0F17]/60 p-2.5">
            <span className="mb-0.5 block text-[11px] font-bold uppercase tracking-wider text-rose-300">
              Why It Mattered
            </span>
            <p className="text-slate-200">{moment.why_it_mattered}</p>
          </div>
          <div className="rounded-lg border border-tactical-border bg-[#0B0F17]/60 p-2.5">
            <span className="mb-0.5 block text-[11px] font-bold uppercase tracking-wider text-emerald-300">
              Better Choice
            </span>
            <p className="text-slate-200">{moment.better_choice}</p>
          </div>
          <div className="rounded-lg border border-tactical-border bg-[#0B0F17]/60 p-2.5">
            <span className="mb-0.5 block text-[11px] font-bold uppercase tracking-wider text-tactical-cyan">
              How a High-Elo Player Approaches This
            </span>
            <p className="text-slate-200">{moment.high_elo_approach}</p>
          </div>
        </div>

        {moment.coach_clip && (
          <details className="mt-1 overflow-hidden rounded-lg border border-tactical-cyan/35 bg-[#101724]">
            <summary className="flex cursor-pointer list-none items-center justify-between px-3.5 py-2 text-xs font-bold text-tactical-cyan hover:bg-tactical-cyan/5">
              <span className="inline-flex items-center gap-1.5">
                <Play className="h-3.5 w-3.5 fill-current" />
                Watch Coach Concept Clip: {moment.coach_clip.coach} —{" "}
                {moment.coach_clip.title}
              </span>
              <span className="font-mono text-slate-400">
                {Math.round(moment.coach_clip.duration_sec)}s
              </span>
            </summary>
            <div className="border-t border-tactical-border p-3">
              <div className="mb-2 flex items-center justify-between text-xs text-slate-400">
                <span>
                  Type: {moment.coach_clip.clip_type.replace("_", " ")}
                </span>
                <a
                  href={moment.coach_clip.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-tactical-cyan hover:underline"
                >
                  Original YouTube Video <ExternalLink className="h-3 w-3" />
                </a>
              </div>
              {moment.coach_clip.video_url && (
                <video
                  controls
                  preload="metadata"
                  src={moment.coach_clip.video_url}
                  className="max-h-[250px] w-full rounded bg-black"
                />
              )}
            </div>
          </details>
        )}
      </div>
    </div>
  );
}

export function ReportViewer({
  report,
  bundledCoachClips,
  htmlDownloadUrl,
  isDemo = false,
}: ReportViewerProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [activeTab, setActiveTab] = useState<ActiveTab>("overview");
  const [polarityFilter, setPolarityFilter] = useState<"all" | Polarity>("all");
  const [categoryFilter, setCategoryFilter] = useState<string>("all");
  const [coachFilter, setCoachFilter] = useState<string>("all");
  const [vaultQuery, setVaultQuery] = useState<string>("");
  const [lightbox, setLightbox] = useState<{ src: string; caption: string } | null>(
    null
  );

  // Auto-pause all other <video> elements when any video begins playing
  useEffect(() => {
    function handlePlay(e: Event) {
      const target = e.target as HTMLElement | null;
      if (target && target.tagName === "VIDEO") {
        document.querySelectorAll("video").forEach((vid) => {
          if (vid !== target && !vid.paused) {
            vid.pause();
          }
        });
      }
    }
    document.addEventListener("play", handlePlay, true);
    return () => document.removeEventListener("play", handlePlay, true);
  }, []);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") setLightbox(null);
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  function jumpToRound(roundNum: number) {
    setActiveTab("rounds");
    setTimeout(() => {
      const el = document.getElementById(`round-card-${roundNum}`);
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 50);
  }

  function downloadJsonReport() {
    const blob = new Blob([JSON.stringify(report, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${report.match_meta.match_id}_coaching_report.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const distinctCoaches = useMemo(
    () => Array.from(new Set(bundledCoachClips.map((c) => c.coach))).sort(),
    [bundledCoachClips]
  );

  const filteredVaultClips = useMemo(() => {
    const q = vaultQuery.trim().toLowerCase();
    return bundledCoachClips.filter((clip) => {
      const coachOk =
        coachFilter === "all" || clip.coach.toLowerCase() === coachFilter;
      if (!coachOk) return false;
      if (!q) return true;
      const hay = `${clip.coach} ${clip.title} ${clip.tags.join(" ")} ${clip.mistakes.join(" ")}`.toLowerCase();
      return hay.includes(q);
    });
  }, [bundledCoachClips, coachFilter, vaultQuery]);

  return (
    <div ref={containerRef} className="min-h-screen bg-tactical-bg text-slate-100">
      {isDemo && (
        <div className="border-b border-tactical-cyan/30 bg-tactical-cyan/10 px-5 py-2.5 text-center text-xs sm:text-sm">
          <span className="font-bold text-tactical-cyan">Interactive Demo Mode:</span>{" "}
          Inspecting a real 9-round Ascendant 2 Astra VOD review on Corrode.{" "}
          <Link
            href="/login"
            className="ml-2 font-bold text-white underline decoration-tactical-red underline-offset-4 hover:text-tactical-cyan"
          >
            Sign in to submit your own Valorant VOD →
          </Link>
        </div>
      )}

      {/* Match Sub-Header & Tabs */}
      <div className="border-b border-tactical-border bg-gradient-to-b from-[#131B2B] to-[#0E1420]">
        <div className="mx-auto max-w-7xl px-5 pt-5">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded bg-tactical-red px-2 py-0.5 text-[11px] font-extrabold uppercase tracking-wider text-white">
                  VOD Review
                </span>
                <span className="rounded border border-tactical-cyan/40 bg-tactical-cyan/10 px-2.5 py-0.5 text-xs font-semibold text-tactical-cyan">
                  {report.match_meta.assessed_rank}
                </span>
                <span className="rounded border border-tactical-border bg-tactical-elevated px-2.5 py-0.5 text-xs font-semibold text-slate-300">
                  {report.match_meta.rounds_analyzed} Rounds Analyzed
                </span>
              </div>
              <h1 className="mt-1.5 text-xl font-extrabold tracking-tight text-white sm:text-2xl">
                {report.match_meta.player_label} — {report.match_meta.map_name} (
                {report.match_meta.agent_name})
              </h1>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              {report.match_meta.source_url && (
                <a
                  href={report.match_meta.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-1.5 text-xs font-semibold text-slate-200 hover:border-tactical-cyan hover:text-tactical-cyan"
                >
                  Source VOD <ExternalLink className="h-3.5 w-3.5" />
                </a>
              )}
              {htmlDownloadUrl ? (
                <a
                  href={htmlDownloadUrl}
                  download
                  className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-green/40 bg-tactical-green/15 px-3 py-1.5 text-xs font-bold text-emerald-300 hover:border-tactical-green"
                >
                  <Download className="h-3.5 w-3.5" />
                  {htmlDownloadUrl.split("?")[0].endsWith(".zip")
                    ? "Download offline report (.zip)"
                    : "Download Offline HTML"}
                </a>
              ) : (
                <button
                  type="button"
                  onClick={downloadJsonReport}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-1.5 text-xs font-semibold text-slate-200 hover:border-tactical-cyan"
                >
                  <Download className="h-3.5 w-3.5" />
                  Export Report JSON
                </button>
              )}
            </div>
          </div>

          {/* 4-Tab Bar */}
          <div className="flex gap-1.5 overflow-x-auto">
            {(
              [
                ["overview", "Overview & Top Leaks"],
                ["rounds", `Round-by-Round Breakdown (${report.rounds.length})`],
                [
                  "practice",
                  `Personalized Practice Plan (${report.practice_plan.drills.length})`,
                ],
                ["vault", `Coach Clip Library (${bundledCoachClips.length})`],
              ] as Array<[ActiveTab, string]>
            ).map(([tabId, label]) => (
              <button
                key={tabId}
                type="button"
                onClick={() => setActiveTab(tabId)}
                className={`whitespace-nowrap rounded-t-lg border-b-[3px] px-4 py-2.5 text-sm font-semibold transition ${
                  activeTab === tabId
                    ? "border-tactical-red bg-tactical-red/10 text-white"
                    : "border-transparent text-slate-400 hover:bg-white/5 hover:text-slate-200"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="mx-auto max-w-7xl px-5 py-6">
        {/* ==================== TAB 1: OVERVIEW ==================== */}
        {activeTab === "overview" && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              {/* Verdict & Strengths */}
              <div className="rounded-xl border border-tactical-border bg-tactical-surface p-5 lg:col-span-7">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <h2 className="text-lg font-bold text-white">
                    Executive Coach Verdict
                  </h2>
                  <span className="rounded border border-tactical-cyan/40 bg-tactical-cyan/10 px-2.5 py-0.5 text-xs font-semibold text-tactical-cyan">
                    2026 Patch 13.11 Meta
                  </span>
                </div>
                <p className="mb-4 rounded-lg border-l-4 border-tactical-cyan bg-tactical-elevated p-3.5 text-sm leading-relaxed text-slate-200">
                  {report.executive_summary.overall_verdict}
                </p>
                <div className="mb-4 rounded-lg border border-tactical-cyan/25 bg-tactical-cyan/5 p-3 text-xs text-slate-300">
                  <strong className="text-tactical-cyan">
                    Active Rank Coaching Lens:
                  </strong>{" "}
                  {report.match_meta.rank_lens}
                </div>
                <div className="rounded-lg border border-tactical-green/30 bg-tactical-green/10 p-3.5">
                  <h3 className="mb-2 flex items-center gap-1.5 text-xs font-extrabold uppercase tracking-wider text-emerald-400">
                    <CheckCircle2 className="h-4 w-4" />
                    Keep Doing These (Verified Match Strengths)
                  </h3>
                  <ul className="list-disc space-y-1.5 pl-5 text-sm text-emerald-100">
                    {report.executive_summary.top_strengths.map((st, idx) => (
                      <li key={idx}>{st}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* 6-Pillar Scorecard */}
              <div className="rounded-xl border border-tactical-border bg-tactical-surface p-5 lg:col-span-5">
                <div className="mb-4 flex items-center justify-between">
                  <h2 className="text-lg font-bold text-white">
                    6-Pillar Skill Scorecard
                  </h2>
                  <span className="rounded border border-tactical-border bg-tactical-elevated px-2.5 py-0.5 font-mono text-xs text-slate-400">
                    1 – 10 Scale
                  </span>
                </div>
                <div className="flex flex-col items-center gap-5 sm:flex-row">
                  <RadarChartSvg scores={report.executive_summary.category_scores} />
                  <div className="w-full space-y-3">
                    {PILLAR_DEFS.map((p) => {
                      const val = Number(
                        report.executive_summary.category_scores[p.key] ?? 5
                      );
                      const fillCls =
                        val >= 7
                          ? "from-tactical-cyan to-tactical-green"
                          : val >= 5.5
                          ? "from-tactical-amber to-yellow-400"
                          : "from-tactical-red to-rose-400";
                      return (
                        <div key={p.key}>
                          <div className="mb-1 flex justify-between text-xs font-semibold">
                            <span className="text-slate-200">{p.label}</span>
                            <span className="font-mono text-tactical-cyan">
                              {val.toFixed(1)} / 10
                            </span>
                          </div>
                          <div className="h-2 overflow-hidden rounded-full border border-tactical-border bg-[#0B101B]">
                            <div
                              className={`h-full rounded-full bg-gradient-to-r ${fillCls}`}
                              style={{ width: `${Math.min(100, val * 10)}%` }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            </div>

            {/* Top Recurring Leaks */}
            <div className="rounded-xl border border-tactical-border bg-tactical-surface p-5">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <h2 className="flex items-center gap-2 text-lg font-bold text-white">
                  <Target className="h-5 w-5 text-tactical-red" />
                  Top Priority Leaks Costing Rounds
                </h2>
                <span className="rounded border border-tactical-red/40 bg-tactical-red/15 px-2.5 py-0.5 text-xs font-bold text-rose-300">
                  Fix These First (Rank-Calibrated Cap)
                </span>
              </div>

              <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
                {report.executive_summary.top_leaks.map((leak) => (
                  <div
                    key={leak.mistake_id}
                    className="flex flex-col gap-3 rounded-xl border border-tactical-red/35 border-t-4 border-t-tactical-red bg-tactical-elevated/60 p-4"
                  >
                    <div>
                      <span className="inline-block rounded border border-tactical-red/40 bg-tactical-red/15 px-2 py-0.5 font-mono text-xs font-bold text-rose-300">
                        {leak.mistake_id} · {leak.occurrences}x Occurrences
                      </span>
                      <h3 className="mt-1.5 text-base font-bold text-white">
                        {leak.title}
                      </h3>
                    </div>

                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="text-xs text-slate-400">
                        Jump to round:
                      </span>
                      {leak.rounds_affected.map((rn) => (
                        <button
                          key={rn}
                          type="button"
                          onClick={() => jumpToRound(rn)}
                          className="rounded border border-tactical-cyan/40 bg-tactical-surface px-2 py-0.5 font-mono text-xs font-bold text-tactical-cyan transition hover:bg-tactical-cyan hover:text-[#0B0F17]"
                        >
                          R{rn}
                        </button>
                      ))}
                    </div>

                    <div className="rounded-lg border border-tactical-border bg-tactical-surface p-3 text-xs leading-relaxed text-slate-200">
                      <strong className="text-white">Why It Costs Rounds:</strong>{" "}
                      {leak.why_it_costs_rounds}
                    </div>

                    <div className="rounded-lg border border-tactical-green/30 bg-tactical-green/10 p-3 text-xs leading-relaxed text-emerald-100">
                      <strong className="text-emerald-400">Concrete Fix:</strong>{" "}
                      {leak.fix_summary}
                    </div>

                    {leak.coach_clip?.video_url && (
                      <div className="mt-auto pt-1">
                        <div className="mb-1 flex items-center justify-between text-xs">
                          <span className="font-bold text-tactical-cyan">
                            {leak.coach_clip.coach} — {leak.coach_clip.title}
                          </span>
                          <span className="font-mono text-slate-400">
                            {Math.round(leak.coach_clip.duration_sec)}s
                          </span>
                        </div>
                        <video
                          controls
                          preload="metadata"
                          src={leak.coach_clip.video_url}
                          className="max-h-[200px] w-full rounded-lg border border-tactical-border bg-black"
                        />
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ==================== TAB 2: ROUNDS ==================== */}
        {activeTab === "rounds" && (
          <div className="space-y-5">
            {/* Round Strip */}
            <div className="flex flex-wrap gap-2 rounded-xl border border-tactical-border bg-tactical-surface p-3.5">
              {report.rounds.map((rd) => {
                const isWin = /win|won/i.test(rd.outcome);
                const isLoss = /loss|lost/i.test(rd.outcome);
                return (
                  <button
                    key={rd.round_number}
                    type="button"
                    onClick={() => {
                      const el = document.getElementById(
                        `round-card-${rd.round_number}`
                      );
                      if (el)
                        el.scrollIntoView({ behavior: "smooth", block: "start" });
                    }}
                    className={`flex min-w-[70px] flex-col items-center rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-1.5 transition hover:-translate-y-0.5 hover:border-tactical-cyan ${
                      isWin
                        ? "border-b-[3px] border-b-tactical-green"
                        : isLoss
                        ? "border-b-[3px] border-b-tactical-red"
                        : ""
                    }`}
                  >
                    <span className="font-mono text-sm font-extrabold text-white">
                      R{rd.round_number}
                    </span>
                    <span className="text-[11px] text-slate-400">
                      {rd.side} · {rd.moments.length}m
                    </span>
                  </button>
                );
              })}
            </div>

            {/* Filter Bar */}
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-tactical-border bg-tactical-surface p-3.5">
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="mr-1 text-xs font-bold uppercase tracking-wider text-slate-400">
                  Show:
                </span>
                {(
                  [
                    ["all", "All Moments"],
                    ["mistake", "Mistakes"],
                    ["good_play", "Good Plays"],
                    ["missed_opportunity", "Missed Opportunities"],
                  ] as Array<["all" | Polarity, string]>
                ).map(([val, lbl]) => (
                  <button
                    key={val}
                    type="button"
                    onClick={() => setPolarityFilter(val)}
                    className={`rounded-md border px-2.5 py-1 text-xs font-semibold transition ${
                      polarityFilter === val
                        ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                        : "border-tactical-border bg-tactical-elevated text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {lbl}
                  </button>
                ))}
              </div>

              <div className="flex flex-wrap items-center gap-1.5">
                <span className="mr-1 text-xs font-bold uppercase tracking-wider text-slate-400">
                  Category:
                </span>
                {[
                  "all",
                  "aim",
                  "movement",
                  "positioning",
                  "utility",
                  "teamplay",
                  "economy",
                  "macro",
                ].map((cat) => (
                  <button
                    key={cat}
                    type="button"
                    onClick={() => setCategoryFilter(cat)}
                    className={`rounded-md border px-2.5 py-1 text-xs font-semibold capitalize transition ${
                      categoryFilter === cat
                        ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                        : "border-tactical-border bg-tactical-elevated text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {cat}
                  </button>
                ))}
              </div>
            </div>

            {/* Round Cards */}
            {report.rounds.map((rd) => {
              const visibleMoments = rd.moments.filter((m) => {
                const polOk =
                  polarityFilter === "all" || m.polarity === polarityFilter;
                const catOk =
                  categoryFilter === "all" ||
                  m.category.toLowerCase().includes(categoryFilter);
                return polOk && catOk;
              });

              const isWin = /win|won/i.test(rd.outcome);
              const isLoss = /loss|lost/i.test(rd.outcome);
              const bv = rd.buy_audit.verdict;
              const bvClass =
                bv === "Optimal"
                  ? "border-tactical-green/40 bg-tactical-green/15 text-emerald-300"
                  : bv === "Acceptable"
                  ? "border-tactical-cyan/40 bg-tactical-cyan/15 text-tactical-cyan"
                  : bv === "Suboptimal"
                  ? "border-tactical-amber/40 bg-tactical-amber/15 text-amber-300"
                  : "border-tactical-red/40 bg-tactical-red/15 text-rose-300";

              return (
                <article
                  key={rd.round_number}
                  id={`round-card-${rd.round_number}`}
                  className="overflow-hidden rounded-xl border border-tactical-border bg-tactical-surface"
                >
                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-tactical-border bg-gradient-to-r from-[#172033] to-tactical-surface px-5 py-3.5">
                    <div className="flex flex-wrap items-center gap-2.5">
                      <span className="rounded-md border border-tactical-borderStrong bg-[#0B0F17] px-3 py-1 font-mono text-sm font-extrabold text-white">
                        ROUND {rd.round_number}
                      </span>
                      <span className="rounded-md border border-tactical-border bg-tactical-elevated px-2.5 py-1 text-xs font-semibold text-slate-200">
                        {rd.side}
                      </span>
                      {rd.score_before && (
                        <span className="rounded-md border border-tactical-border bg-tactical-elevated px-2.5 py-1 text-xs font-semibold text-slate-300">
                          Score: {rd.score_before}
                        </span>
                      )}
                      <span
                        className={`rounded-md border px-2.5 py-1 text-xs font-bold ${
                          isWin
                            ? "border-tactical-green/40 bg-tactical-green/15 text-emerald-300"
                            : isLoss
                            ? "border-tactical-red/40 bg-tactical-red/15 text-rose-300"
                            : "border-tactical-amber/40 bg-tactical-amber/15 text-amber-300"
                        }`}
                      >
                        {rd.outcome}
                      </span>
                    </div>

                    <div className="flex flex-wrap gap-2">
                      {rd.buy_frame_url && (
                        <button
                          type="button"
                          onClick={() =>
                            setLightbox({
                              src: rd.buy_frame_url!,
                              caption: `Round ${rd.round_number} — Buy Phase & HUD Audit`,
                            })
                          }
                          className="rounded-md border border-tactical-border bg-[#0E1420] px-2.5 py-1 text-xs font-semibold text-slate-300 hover:border-tactical-cyan hover:text-tactical-cyan"
                        >
                          View Buy HUD ⤢
                        </button>
                      )}
                      {rd.minimap_strip_url && (
                        <button
                          type="button"
                          onClick={() =>
                            setLightbox({
                              src: rd.minimap_strip_url!,
                              caption: `Round ${rd.round_number} — Minimap Trajectory Strip`,
                            })
                          }
                          className="rounded-md border border-tactical-border bg-[#0E1420] px-2.5 py-1 text-xs font-semibold text-slate-300 hover:border-tactical-cyan hover:text-tactical-cyan"
                        >
                          View Minimap Strip ⤢
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Buy Phase Audit Bar */}
                  <div className="flex flex-wrap items-center gap-2.5 border-b border-tactical-border bg-tactical-elevated/50 px-5 py-2.5 text-xs">
                    <strong className="text-white">Buy Phase Audit:</strong>
                    <span className={`rounded border px-2 py-0.5 font-bold ${bvClass}`}>
                      {bv.replace("_", " ")}
                    </span>
                    <span className="rounded border border-tactical-border bg-tactical-surface px-2.5 py-0.5 font-medium text-slate-200">
                      Loadout: {rd.buy_audit.player_loadout}
                    </span>
                    <span className="text-slate-400">{rd.buy_audit.note}</span>
                  </div>

                  <div className="space-y-4 p-5">
                    <p className="text-sm text-slate-300">{rd.round_summary}</p>

                    {rd.what_was_good.length > 0 && (
                      <div className="rounded-lg border border-tactical-green/30 border-l-4 border-l-tactical-green bg-tactical-green/10 p-3.5">
                        <h4 className="mb-1 text-xs font-extrabold uppercase tracking-wider text-emerald-400">
                          What Was Good
                        </h4>
                        <ul className="list-disc space-y-1 pl-5 text-sm text-emerald-100">
                          {rd.what_was_good.map((g, idx) => (
                            <li key={idx}>{g}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {visibleMoments.length > 0 ? (
                      <div className="space-y-4">
                        {visibleMoments.map((m) => (
                          <MomentCard
                            key={m.moment_id}
                            moment={m}
                            onOpenLightbox={(src, caption) =>
                              setLightbox({ src, caption })
                            }
                          />
                        ))}
                      </div>
                    ) : (
                      <p className="text-xs italic text-slate-500">
                        No moments in Round {rd.round_number} match the active
                        filter.
                      </p>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}

        {/* ==================== TAB 3: PRACTICE PLAN ==================== */}
        {activeTab === "practice" && (
          <div className="space-y-6">
            <div className="rounded-xl border border-tactical-border bg-tactical-surface p-5">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <h2 className="flex items-center gap-2 text-lg font-bold text-white">
                  <Sparkles className="h-5 w-5 text-tactical-cyan" />
                  Personalized Daily Practice Routine
                </h2>
                <span className="rounded-md border border-tactical-green/40 bg-tactical-green/15 px-3 py-1 text-xs font-bold text-emerald-300">
                  {report.practice_plan.daily_minutes} Minutes / Day
                </span>
              </div>
              <div className="rounded-lg border-l-4 border-tactical-cyan bg-tactical-elevated p-3.5 text-sm text-slate-200">
                <strong className="text-white">Daily Focus Statement:</strong>{" "}
                {report.practice_plan.focus_statement}
              </div>
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
              {report.practice_plan.drills.map((d) => (
                <div
                  key={d.drill_id}
                  className="flex flex-col gap-3.5 rounded-xl border border-tactical-border border-t-4 border-t-tactical-cyan bg-tactical-surface p-5"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="inline-block rounded border border-tactical-cyan/40 bg-tactical-cyan/10 px-2 py-0.5 font-mono text-xs font-bold text-tactical-cyan">
                        {d.drill_id}
                      </span>
                      <h3 className="mt-1.5 text-base font-bold text-white">
                        {d.name}
                      </h3>
                    </div>
                    <span className="shrink-0 rounded border border-tactical-border bg-tactical-elevated px-2.5 py-1 font-mono text-xs font-semibold text-slate-200">
                      {d.duration_min} min
                    </span>
                  </div>

                  <div className="rounded-lg border border-tactical-red/30 bg-tactical-red/10 p-3 text-xs leading-relaxed text-rose-200">
                    <strong className="text-rose-300">Why Assigned:</strong>{" "}
                    {d.why_assigned}
                  </div>

                  <div className="rounded-lg border border-tactical-border bg-tactical-elevated p-3 text-xs text-slate-300">
                    <strong className="text-white">Setup:</strong> {d.setup}
                  </div>

                  <div>
                    <div className="mb-1.5 text-[11px] font-bold uppercase tracking-wider text-slate-400">
                      Step-by-Step Protocol
                    </div>
                    <ol className="list-decimal space-y-1.5 pl-5 text-xs leading-relaxed text-slate-200">
                      {d.protocol.map((step, idx) => (
                        <li key={idx}>{step}</li>
                      ))}
                    </ol>
                  </div>

                  <div className="rounded-lg border border-tactical-green/40 bg-tactical-green/10 p-3 text-xs text-emerald-100">
                    <strong className="mb-0.5 block text-[11px] uppercase tracking-wider text-emerald-400">
                      Pass / Fail Mastery Benchmark
                    </strong>
                    {d.pass_benchmark}
                  </div>

                  {d.coach_clip?.video_url && (
                    <div className="mt-auto pt-1">
                      <div className="mb-1 flex items-center justify-between text-xs">
                        <span className="font-bold text-tactical-cyan">
                          Coach Demo: {d.coach_clip.coach} —{" "}
                          {d.coach_clip.title}
                        </span>
                        <span className="font-mono text-slate-400">
                          {Math.round(d.coach_clip.duration_sec)}s
                        </span>
                      </div>
                      <video
                        controls
                        preload="metadata"
                        src={d.coach_clip.video_url}
                        className="max-h-[200px] w-full rounded-lg border border-tactical-border bg-black"
                      />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ==================== TAB 4: COACH CLIP VAULT ==================== */}
        {activeTab === "vault" && (
          <div className="rounded-xl border border-tactical-border bg-tactical-surface p-5">
            <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="mr-1 text-xs font-bold uppercase tracking-wider text-slate-400">
                  Coach:
                </span>
                <button
                  type="button"
                  onClick={() => setCoachFilter("all")}
                  className={`rounded-md border px-2.5 py-1 text-xs font-semibold ${
                    coachFilter === "all"
                      ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                      : "border-tactical-border bg-tactical-elevated text-slate-400"
                  }`}
                >
                  All ({bundledCoachClips.length})
                </button>
                {distinctCoaches.map((c) => (
                  <button
                    key={c}
                    type="button"
                    onClick={() => setCoachFilter(c.toLowerCase())}
                    className={`rounded-md border px-2.5 py-1 text-xs font-semibold ${
                      coachFilter === c.toLowerCase()
                        ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                        : "border-tactical-border bg-tactical-elevated text-slate-400"
                    }`}
                  >
                    {c}
                  </button>
                ))}
              </div>

              <div className="relative min-w-[260px]">
                <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                <input
                  type="search"
                  value={vaultQuery}
                  onChange={(e) => setVaultQuery(e.target.value)}
                  placeholder="Filter clips by topic, tag, or coach..."
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated py-1.5 pl-9 pr-3 text-sm text-slate-100 placeholder-slate-500 focus:border-tactical-cyan focus:outline-none"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
              {filteredVaultClips.map((c) => (
                <div
                  key={c.clip_id}
                  className="flex flex-col gap-2.5 rounded-xl border border-tactical-border bg-tactical-elevated/60 p-4"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded border border-tactical-cyan/40 bg-tactical-cyan/10 px-2.5 py-0.5 text-xs font-bold text-tactical-cyan">
                      {c.coach}
                    </span>
                    <span className="font-mono text-xs text-slate-400">
                      {Math.round(c.duration_sec)}s ·{" "}
                      {c.clip_type.replace("_", " ")}
                    </span>
                  </div>
                  <h4 className="text-sm font-bold text-white">{c.title}</h4>
                  {c.video_url && (
                    <video
                      controls
                      preload="metadata"
                      src={c.video_url}
                      className="h-48 w-full rounded-lg border border-tactical-border bg-black object-contain"
                    />
                  )}
                  <div className="flex flex-wrap gap-1">
                    {c.tags.map((t) => (
                      <span
                        key={t}
                        className="rounded border border-tactical-border bg-tactical-surface px-2 py-0.5 font-mono text-[11px] text-slate-400"
                      >
                        #{t}
                      </span>
                    ))}
                    {c.mistakes.map((mk) => (
                      <span
                        key={mk}
                        className="rounded border border-tactical-red/30 bg-tactical-red/10 px-2 py-0.5 font-mono text-[11px] text-rose-300"
                      >
                        {mk.split("_")[0]}
                      </span>
                    ))}
                  </div>
                  <div className="mt-auto flex items-center justify-between pt-1 text-xs">
                    <span className="font-mono text-slate-500">{c.clip_id}</span>
                    <a
                      href={c.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 text-tactical-cyan hover:underline"
                    >
                      YouTube ({Math.round(c.start_sec)}s){" "}
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      {/* Fullscreen Lightbox Modal */}
      {lightbox && (
        <div
          onClick={() => setLightbox(null)}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/90 p-5 backdrop-blur-sm"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="relative flex max-h-[92vh] max-w-[95vw] flex-col items-center gap-3"
          >
            <button
              type="button"
              onClick={() => setLightbox(null)}
              className="absolute -right-3 -top-3 rounded-full bg-tactical-red p-1.5 text-white shadow-lg hover:bg-rose-500"
            >
              <X className="h-4 w-4" />
            </button>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={lightbox.src}
              alt={lightbox.caption}
              className="max-h-[82vh] max-w-[94vw] rounded-lg border border-tactical-cyan shadow-2xl"
            />
            <p className="max-w-3xl text-center text-sm text-slate-200">
              {lightbox.caption}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
