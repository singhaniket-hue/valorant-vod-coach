"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Activity, ExternalLink, RotateCcw, Server } from "lucide-react";
import type { SubmissionRow, WorkerHeartbeatRow } from "@/lib/types";

interface AdminClientProps {
  initialSubmissions: SubmissionRow[];
  heartbeats: WorkerHeartbeatRow[];
}

export function AdminClient({
  initialSubmissions,
  heartbeats,
}: AdminClientProps) {
  const [submissions, setSubmissions] =
    useState<SubmissionRow[]>(initialSubmissions);
  const [retryingId, setRetryingId] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>("all");

  async function handleRetry(id: string) {
    setRetryingId(id);
    try {
      const res = await fetch(`/api/admin/retry/${id}`, { method: "POST" });
      const data = await res.json();
      if (res.ok && data.submission) {
        setSubmissions((prev) =>
          prev.map((s) => (s.id === id ? data.submission : s))
        );
      } else {
        alert(data.error || "Failed to retry submission.");
      }
    } finally {
      setRetryingId(null);
    }
  }

  const filtered = submissions.filter(
    (s) => statusFilter === "all" || s.status === statusFilter
  );

  return (
    <main className="mx-auto max-w-7xl space-y-6 px-5 py-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <span className="rounded bg-tactical-amber/20 px-2.5 py-0.5 text-xs font-extrabold uppercase tracking-wider text-amber-300">
            Admin Console
          </span>
          <h1 className="mt-1 text-2xl font-extrabold text-white">
            VOD Queue &amp; Local 6-Hour Worker Monitor
          </h1>
        </div>
      </div>

      {/* Worker Heartbeat Cards */}
      <section className="rounded-xl border border-tactical-border bg-tactical-surface p-5">
        <h2 className="mb-3 flex items-center gap-2 text-sm font-extrabold uppercase tracking-wider text-tactical-cyan">
          <Server className="h-4 w-4" />
          Local Antigravity Worker Heartbeats
        </h2>
        {heartbeats.length === 0 ? (
          <p className="text-xs text-slate-400">
            No worker heartbeat recorded yet. Run{" "}
            <code className="font-mono text-slate-200">
              python worker/poll_queue.py
            </code>{" "}
            on your local machine to register the first heartbeat.
          </p>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {heartbeats.map((hb) => {
              const ageMin = Math.round(
                (Date.now() - new Date(hb.last_seen_at).getTime()) / 60000
              );
              const healthy = ageMin <= 400; // <= 6.6 hours
              return (
                <div
                  key={hb.worker_id}
                  className="rounded-lg border border-tactical-border bg-tactical-elevated p-4 text-xs"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-bold text-white">
                      {hb.worker_id}
                    </span>
                    <span
                      className={`inline-flex items-center gap-1 rounded px-2 py-0.5 font-bold ${
                        healthy
                          ? "bg-tactical-green/15 text-emerald-300"
                          : "bg-tactical-red/15 text-rose-300"
                      }`}
                    >
                      <Activity className="h-3 w-3" />
                      {hb.status}
                    </span>
                  </div>
                  <p className="mt-1.5 text-slate-400">
                    Host: <strong className="text-slate-200">{hb.hostname || "local"}</strong>{" "}
                    · Backend:{" "}
                    <strong className="text-tactical-cyan">
                      {hb.agent_backend || "antigravity"}
                    </strong>
                  </p>
                  <p className="mt-1 text-slate-400">
                    Last Seen:{" "}
                    <strong className="text-slate-200">
                      {new Date(hb.last_seen_at).toLocaleString()} ({ageMin}m ago)
                    </strong>
                  </p>
                  {hb.last_message && (
                    <p className="mt-1.5 truncate font-mono text-[11px] text-slate-500">
                      {hb.last_message}
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* Queue Filter & Table */}
      <section className="rounded-xl border border-tactical-border bg-tactical-surface p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-bold text-white">
            All Submissions ({filtered.length})
          </h2>
          <div className="flex flex-wrap gap-1.5">
            {[
              "all",
              "queued",
              "downloading",
              "extracting",
              "analyzing",
              "uploading",
              "completed",
              "failed",
            ].map((st) => (
              <button
                key={st}
                type="button"
                onClick={() => setStatusFilter(st)}
                className={`rounded-md border px-2.5 py-1 text-xs font-semibold capitalize ${
                  statusFilter === st
                    ? "border-tactical-cyan bg-tactical-cyan/15 text-tactical-cyan"
                    : "border-tactical-border bg-tactical-elevated text-slate-400"
                }`}
              >
                {st}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-tactical-border text-[11px] uppercase text-slate-400">
              <tr>
                <th className="py-2.5 pr-3">ID / Created</th>
                <th className="py-2.5 pr-3">Source &amp; Window</th>
                <th className="py-2.5 pr-3">Rank / Hints</th>
                <th className="py-2.5 pr-3">Status &amp; Attempts</th>
                <th className="py-2.5 pr-3">Error / Notes</th>
                <th className="py-2.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-tactical-border">
              {filtered.map((s) => (
                <tr key={s.id} className="align-top">
                  <td className="py-3 pr-3">
                    <div className="font-mono font-bold text-slate-200">
                      {s.id.slice(0, 8)}
                    </div>
                    <div className="text-[11px] text-slate-500">
                      {new Date(s.created_at).toLocaleString()}
                    </div>
                  </td>
                  <td className="max-w-xs py-3 pr-3">
                    <div className="truncate font-mono text-slate-300">
                      {s.source_url}
                    </div>
                    <div className="text-[11px] text-slate-500">
                      {s.source_type}
                      {s.clip_window ? ` · ${s.clip_window}` : ""}
                    </div>
                  </td>
                  <td className="py-3 pr-3 text-slate-300">
                    <div>{s.player_rank}</div>
                    <div className="text-[11px] text-slate-500">
                      {[s.map_hint, s.agent_hint].filter(Boolean).join(" · ") ||
                        "Auto HUD"}
                    </div>
                  </td>
                  <td className="py-3 pr-3">
                    <span className="rounded border border-tactical-border bg-tactical-elevated px-2 py-0.5 font-mono font-bold uppercase text-tactical-cyan">
                      {s.status}
                    </span>
                    <div className="mt-1 text-[11px] text-slate-500">
                      Attempts: {s.attempt_count}
                      {s.worker_id ? ` · ${s.worker_id}` : ""}
                    </div>
                  </td>
                  <td className="max-w-xs py-3 pr-3">
                    {s.error_message ? (
                      <span className="text-rose-300">{s.error_message}</span>
                    ) : (
                      <span className="text-slate-500">{s.notes || "—"}</span>
                    )}
                  </td>
                  <td className="py-3 text-right">
                    <div className="inline-flex items-center gap-1.5">
                      {s.status === "completed" && (
                        <Link
                          href={`/reports/${s.id}`}
                          className="inline-flex items-center gap-1 rounded border border-tactical-green/40 bg-tactical-green/15 px-2.5 py-1 font-bold text-emerald-300"
                        >
                          Report <ExternalLink className="h-3 w-3" />
                        </Link>
                      )}
                      {(s.status === "failed" || s.status !== "queued") && (
                        <button
                          type="button"
                          disabled={retryingId === s.id}
                          onClick={() => handleRetry(s.id)}
                          className="inline-flex items-center gap-1 rounded border border-tactical-amber/40 bg-tactical-amber/15 px-2.5 py-1 font-bold text-amber-300 hover:border-tactical-amber disabled:opacity-50"
                        >
                          <RotateCcw className="h-3 w-3" />
                          Re-Queue
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
