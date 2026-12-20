"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Clock,
  CloudUpload,
  HardDrive,
  Loader2,
  RefreshCw,
  Youtube,
} from "lucide-react";
import {
  MAX_DIRECT_UPLOAD_BYTES,
  VALORANT_AGENTS,
  VALORANT_MAPS,
  VALORANT_RANKS,
  isValidClipWindow,
  isValidGdriveUrl,
  isValidYoutubeUrl,
} from "@/lib/constants";
import type { SourceType, SubmissionRow, SubmissionStatus } from "@/lib/types";

interface DashboardClientProps {
  initialSubmissions: SubmissionRow[];
  userEmail: string;
  defaultRank?: string;
  weeklyQuota?: number;
  isAdmin?: boolean;
}

const STATUS_META: Record<
  SubmissionStatus,
  { label: string; badgeCls: string; hint: string }
> = {
  queued: {
    label: "Queued",
    badgeCls: "border-tactical-cyan/40 bg-tactical-cyan/15 text-tactical-cyan",
    hint: "Waiting for next 6-hour coaching batch.",
  },
  downloading: {
    label: "Downloading",
    badgeCls: "border-tactical-amber/40 bg-tactical-amber/15 text-amber-300",
    hint: "Worker claimed job and is fetching your gameplay slice.",
  },
  extracting: {
    label: "Extracting HUD & Filmstrips",
    badgeCls: "border-tactical-amber/40 bg-tactical-amber/15 text-amber-300",
    hint: "Segmenting rounds, minimap strips, and 4-FPS gunfight sheets.",
  },
  analyzing: {
    label: "AI Coach Reviewing",
    badgeCls: "border-purple-400/40 bg-purple-500/15 text-purple-300",
    hint: "Performing round-by-round VOD audit & telestrator annotations.",
  },
  uploading: {
    label: "Packaging Report",
    badgeCls: "border-tactical-cyan/40 bg-tactical-cyan/15 text-tactical-cyan",
    hint: "Uploading private gameplay clips & overlays to Cloudflare R2.",
  },
  completed: {
    label: "Completed",
    badgeCls: "border-tactical-green/40 bg-tactical-green/15 text-emerald-300",
    hint: "Interactive coaching dashboard ready!",
  },
  failed: {
    label: "Failed",
    badgeCls: "border-tactical-red/40 bg-tactical-red/15 text-rose-300",
    hint: "Could not process video—check source permissions or clip window.",
  },
};

export function DashboardClient({
  initialSubmissions,
  userEmail,
  defaultRank = "Gold",
  weeklyQuota = 2,
  isAdmin = false,
}: DashboardClientProps) {
  const [submissions, setSubmissions] =
    useState<SubmissionRow[]>(initialSubmissions);
  const [sourceType, setSourceType] = useState<SourceType>("youtube");
  const [sourceUrl, setSourceUrl] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);

  const [playerRank, setPlayerRank] = useState(defaultRank);
  const [agentHint, setAgentHint] = useState("Auto-Detect from HUD");
  const [mapHint, setMapHint] = useState("Auto-Detect from HUD");
  const [clipWindow, setClipWindow] = useState("");
  const [notes, setNotes] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  async function refreshList() {
    setRefreshing(true);
    try {
      const res = await fetch("/api/submissions", { cache: "no-store" });
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data.submissions)) {
          setSubmissions(data.submissions);
        }
      }
    } finally {
      setRefreshing(false);
    }
  }

  useEffect(() => {
    const hasActive = submissions.some(
      (s) => s.status !== "completed" && s.status !== "failed"
    );
    if (!hasActive) return;
    const timer = setInterval(refreshList, 30000);
    return () => clearInterval(timer);
  }, [submissions]);

  const activeCount = submissions.filter(
    (s) => s.status !== "completed" && s.status !== "failed"
  ).length;

  const sevenDaysAgo = Date.now() - 7 * 24 * 3600 * 1000;
  const usedThisWeek = submissions.filter(
    (s) =>
      s.status !== "failed" && new Date(s.created_at).getTime() >= sevenDaysAgo
  ).length;

  async function uploadDirectFileToR2(file: File): Promise<string> {
    const presignRes = await fetch("/api/uploads/presign", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        filename: file.name,
        contentType: file.type || "video/mp4",
        sizeBytes: file.size,
      }),
    });
    const presignData = await presignRes.json();
    if (!presignRes.ok) {
      throw new Error(presignData.error || "Failed to prepare upload URL.");
    }

    await new Promise<void>((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("PUT", presignData.uploadUrl);
      xhr.setRequestHeader("Content-Type", file.type || "video/mp4");
      xhr.upload.onprogress = (evt) => {
        if (evt.lengthComputable) {
          setUploadProgress(Math.round((evt.loaded / evt.total) * 100));
        }
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) resolve();
        else reject(new Error(`R2 upload failed with HTTP ${xhr.status}`));
      };
      xhr.onerror = () => reject(new Error("Network error during R2 upload."));
      xhr.send(file);
    });

    return presignData.objectKey as string;
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccessMsg(null);

    if (!isValidClipWindow(clipWindow)) {
      setError(
        "Clip window must be MM:SS-MM:SS or HH:MM:SS-HH:MM:SS spanning 30s to 25m (e.g. 01:18:20-01:33:20)."
      );
      return;
    }

    if (sourceType === "youtube" && !isValidYoutubeUrl(sourceUrl)) {
      setError(
        "Enter a valid YouTube video or livestream URL (e.g. https://www.youtube.com/watch?v=...)."
      );
      return;
    }
    if (sourceType === "gdrive" && !isValidGdriveUrl(sourceUrl)) {
      setError(
        "Enter a valid Google Drive shared file URL (make sure link sharing is set to 'Anyone with the link')."
      );
      return;
    }
    if (sourceType === "r2_upload") {
      if (!selectedFile) {
        setError("Select an MP4/MKV/MOV video file (<= 500 MB) to upload.");
        return;
      }
      if (selectedFile.size > MAX_DIRECT_UPLOAD_BYTES) {
        setError("File exceeds the 500 MB direct upload limit.");
        return;
      }
    }

    setSubmitting(true);
    setUploadProgress(sourceType === "r2_upload" ? 0 : null);

    try {
      let r2Key: string | null = null;
      if (sourceType === "r2_upload" && selectedFile) {
        r2Key = await uploadDirectFileToR2(selectedFile);
      }

      const res = await fetch("/api/submissions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          source_type: sourceType,
          source_url:
            sourceType === "r2_upload" ? `r2://${r2Key}` : sourceUrl.trim(),
          r2_raw_upload_key: r2Key,
          player_rank: playerRank,
          agent_hint: agentHint,
          map_hint: mapHint,
          clip_window: clipWindow.trim() || null,
          notes: notes.trim() || null,
        }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || "Submission failed.");
      }

      setSubmissions((prev) => [data.submission, ...prev]);
      setSourceUrl("");
      setSelectedFile(null);
      setClipWindow("");
      setNotes("");
      setSuccessMsg(
        "Gameplay queued! Your VOD will be analyzed in the next 6-hour coaching batch and emailed to you."
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unexpected submission error.");
    } finally {
      setSubmitting(false);
      setUploadProgress(null);
    }
  }

  return (
    <main className="mx-auto max-w-7xl px-5 py-8">
      {/* Header & Quota Strip */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-white">Player Hub</h1>
          <p className="text-xs text-slate-400">Signed in as {userEmail}</p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 text-xs">
          <span className="rounded-lg border border-tactical-border bg-tactical-surface px-3 py-1.5 font-semibold text-slate-200">
            Active Queue:{" "}
            <strong className="font-mono text-tactical-cyan">
              {activeCount} / {isAdmin ? "∞" : "1"}
            </strong>
          </span>
          <span className="rounded-lg border border-tactical-border bg-tactical-surface px-3 py-1.5 font-semibold text-slate-200">
            7-Day Quota:{" "}
            <strong className="font-mono text-emerald-400">
              {usedThisWeek} / {isAdmin ? "∞" : weeklyQuota}
            </strong>
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Left: Submit New Gameplay Form */}
        <section className="rounded-2xl border border-tactical-border bg-tactical-surface p-6 lg:col-span-5">
          <h2 className="mb-1 text-lg font-bold text-white">
            Submit New Gameplay VOD
          </h2>
          <div className="mb-5 flex items-start gap-2 rounded-lg border border-tactical-cyan/30 bg-tactical-cyan/10 p-3 text-xs text-slate-200">
            <Clock className="mt-0.5 h-4 w-4 shrink-0 text-tactical-cyan" />
            <span>
              Reviews are processed automatically every 6 hours—you&apos;ll
              receive an email as soon as your dashboard is ready.
            </span>
          </div>

          {/* 3 Source Tabs */}
          <div className="mb-4 grid grid-cols-3 gap-1.5 rounded-xl border border-tactical-border bg-[#0B0F17] p-1 text-xs font-bold">
            {(
              [
                ["youtube", "YouTube Link", Youtube],
                ["gdrive", "Google Drive", HardDrive],
                ["r2_upload", "Direct MP4", CloudUpload],
              ] as const
            ).map(([st, lbl, Icon]) => (
              <button
                key={st}
                type="button"
                onClick={() => {
                  setSourceType(st);
                  setError(null);
                }}
                className={`flex items-center justify-center gap-1.5 rounded-lg py-2 transition ${
                  sourceType === st
                    ? "bg-tactical-elevated text-tactical-cyan"
                    : "text-slate-400 hover:text-slate-200"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {lbl}
              </button>
            ))}
          </div>

          {error && (
            <div className="mb-4 flex items-start gap-2 rounded-lg border border-tactical-red/40 bg-tactical-red/15 p-3 text-xs text-rose-200">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-tactical-red" />
              <span>{error}</span>
            </div>
          )}
          {successMsg && (
            <div className="mb-4 flex items-start gap-2 rounded-lg border border-tactical-green/40 bg-tactical-green/15 p-3 text-xs text-emerald-200">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-tactical-green" />
              <span>{successMsg}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {sourceType === "youtube" && (
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-300">
                  YouTube Video or Livestream URL *
                </label>
                <input
                  type="url"
                  required
                  value={sourceUrl}
                  onChange={(e) => setSourceUrl(e.target.value)}
                  placeholder="https://www.youtube.com/watch?v=..."
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-tactical-cyan focus:outline-none"
                />
                <p className="mt-1 text-[11px] text-slate-500">
                  Unlisted or Public VODs supported. For multi-hour streams, add
                  a 12–20 min Clip Window below.
                </p>
              </div>
            )}

            {sourceType === "gdrive" && (
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-300">
                  Google Drive Video Link *
                </label>
                <input
                  type="url"
                  required
                  value={sourceUrl}
                  onChange={(e) => setSourceUrl(e.target.value)}
                  placeholder="https://drive.google.com/file/d/.../view"
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-tactical-cyan focus:outline-none"
                />
                <p className="mt-1 text-[11px] text-slate-500">
                  Set General Access to &ldquo;Anyone with the link → Viewer&rdquo;.
                </p>
              </div>
            )}

            {sourceType === "r2_upload" && (
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-300">
                  Direct Gameplay Video Upload (&le; 500 MB) *
                </label>
                <input
                  type="file"
                  accept="video/mp4,video/x-matroska,video/quicktime,video/webm"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-2 text-xs text-slate-300 file:mr-3 file:rounded-md file:border-0 file:bg-tactical-red file:px-3 file:py-1 file:text-xs file:font-bold file:text-white"
                />
                {uploadProgress !== null && (
                  <div className="mt-2">
                    <div className="mb-1 flex justify-between text-[11px] text-tactical-cyan">
                      <span>Uploading directly to private R2 vault...</span>
                      <span className="font-mono">{uploadProgress}%</span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-[#0B0F17]">
                      <div
                        className="h-full bg-tactical-cyan transition-all"
                        style={{ width: `${uploadProgress}%` }}
                      />
                    </div>
                  </div>
                )}
              </div>
            )}

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-300">
                  Current Rank *
                </label>
                <select
                  value={playerRank}
                  onChange={(e) => setPlayerRank(e.target.value)}
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-2.5 py-2 text-sm text-white focus:border-tactical-cyan focus:outline-none"
                >
                  {VALORANT_RANKS.map((r) => (
                    <option key={r} value={r}>
                      {r}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-300">
                  Agent (Optional)
                </label>
                <select
                  value={agentHint}
                  onChange={(e) => setAgentHint(e.target.value)}
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-2.5 py-2 text-sm text-white focus:border-tactical-cyan focus:outline-none"
                >
                  {VALORANT_AGENTS.map((a) => (
                    <option key={a} value={a}>
                      {a}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-300">
                  Map (Optional)
                </label>
                <select
                  value={mapHint}
                  onChange={(e) => setMapHint(e.target.value)}
                  className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-2.5 py-2 text-sm text-white focus:border-tactical-cyan focus:outline-none"
                >
                  {VALORANT_MAPS.map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-300">
                Clip Window (Optional — Recommended for Livestreams)
              </label>
              <input
                type="text"
                value={clipWindow}
                onChange={(e) => setClipWindow(e.target.value)}
                placeholder="e.g. 01:18:20-01:33:20 or 04:00-18:30 (max 25m)"
                className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-2 font-mono text-xs text-white placeholder-slate-500 focus:border-tactical-cyan focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-300">
                Coaching Focus / Notes (Optional)
              </label>
              <textarea
                rows={2}
                maxLength={600}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="e.g. Struggling with attack Mid control and losing 5v4 advantages..."
                className="w-full rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-tactical-cyan focus:outline-none"
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-tactical-red px-4 py-3 text-sm font-extrabold uppercase tracking-wide text-white shadow transition hover:bg-[#ff5c69] disabled:opacity-50"
            >
              {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
              Queue Gameplay for Coaching Review
            </button>
          </form>
        </section>

        {/* Right: My Submissions List */}
        <section className="rounded-2xl border border-tactical-border bg-tactical-surface p-6 lg:col-span-7">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-bold text-white">
              My VOD Submissions ({submissions.length})
            </h2>
            <button
              type="button"
              onClick={refreshList}
              disabled={refreshing}
              className="inline-flex items-center gap-1.5 rounded-lg border border-tactical-border bg-tactical-elevated px-3 py-1.5 text-xs font-semibold text-slate-300 hover:border-tactical-cyan hover:text-tactical-cyan"
            >
              <RefreshCw
                className={`h-3.5 w-3.5 ${refreshing ? "animate-spin" : ""}`}
              />
              Refresh
            </button>
          </div>

          {submissions.length === 0 ? (
            <div className="rounded-xl border border-dashed border-tactical-border bg-tactical-elevated/40 p-10 text-center">
              <p className="text-sm font-semibold text-slate-300">
                No VOD submissions yet.
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Submit a YouTube link, Google Drive video, or direct MP4 on the
                left—or explore the{" "}
                <Link href="/demo" className="text-tactical-cyan underline">
                  Interactive Demo Report
                </Link>
                .
              </p>
            </div>
          ) : (
            <div className="space-y-3.5">
              {submissions.map((sub) => {
                const meta = STATUS_META[sub.status] || STATUS_META.queued;
                return (
                  <div
                    key={sub.id}
                    className="rounded-xl border border-tactical-border bg-tactical-elevated p-4"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-2.5">
                      <div className="space-y-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span
                            className={`rounded border px-2.5 py-0.5 text-xs font-bold ${meta.badgeCls}`}
                          >
                            {meta.label}
                            {sub.status === "queued" &&
                              typeof sub.queue_position === "number" &&
                              sub.queue_position > 0 &&
                              ` (#${sub.queue_position} in queue)`}
                          </span>
                          <span className="rounded border border-tactical-border bg-tactical-surface px-2 py-0.5 text-xs font-semibold text-slate-300">
                            {sub.player_rank}
                          </span>
                          {sub.map_hint && (
                            <span className="rounded border border-tactical-border bg-tactical-surface px-2 py-0.5 text-xs text-slate-300">
                              {sub.map_hint}
                            </span>
                          )}
                          {sub.agent_hint && (
                            <span className="rounded border border-tactical-border bg-tactical-surface px-2 py-0.5 text-xs text-slate-300">
                              {sub.agent_hint}
                            </span>
                          )}
                        </div>
                        <p className="max-w-md truncate font-mono text-xs text-slate-400">
                          {sub.source_url}
                          {sub.clip_window ? ` [${sub.clip_window}]` : ""}
                        </p>
                        <p className="text-[11px] text-slate-500">
                          Submitted {new Date(sub.created_at).toLocaleString()} ·{" "}
                          {meta.hint}
                        </p>
                      </div>

                      {sub.status === "completed" && (
                        <Link
                          href={`/reports/${sub.id}`}
                          className="inline-flex items-center gap-1.5 rounded-lg bg-tactical-green px-3.5 py-2 text-xs font-extrabold text-[#06130E] shadow transition hover:bg-emerald-400"
                        >
                          Open Report <ArrowRight className="h-3.5 w-3.5" />
                        </Link>
                      )}
                    </div>

                    {sub.status === "failed" && sub.error_message && (
                      <div className="mt-2.5 rounded-lg border border-tactical-red/30 bg-tactical-red/10 p-2.5 text-xs text-rose-200">
                        <strong>Reason:</strong> {sub.error_message}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
