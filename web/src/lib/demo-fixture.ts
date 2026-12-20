import clipsIndexJson from "@/data/clips_index.json";
import demoReportJson from "@/data/demo_report.json";
import type { CoachClipMeta, CoachingReport } from "./types";

export function getCoachClipsCatalog(): Record<string, CoachClipMeta> {
  const map: Record<string, CoachClipMeta> = {};
  for (const clip of clipsIndexJson.clips as CoachClipMeta[]) {
    map[clip.clip_id] = clip;
  }
  return map;
}

/**
 * Returns a sanitized, immediately playable demo coaching report hydrated
 * with bundled `/demo-assets/...` static previews (real Corrode / Astra / Ascendant 2
 * round analysis, all 9 real telestrator PNG overlays, and real sample MP4 clips).
 */
export function getDemoCoachingBundle(): {
  report: CoachingReport;
  bundledCoachClips: CoachClipMeta[];
} {
  const catalog = getCoachClipsCatalog();
  const report = structuredClone(demoReportJson) as unknown as CoachingReport;
  report.match_meta.player_label = "Sample Player (Ascendant 2 · Astra on Corrode)";

  // Map demo coach clips to bundled lightweight preview MP4s (or R2 public base if set)
  const publicCoachBase = process.env.R2_PUBLIC_COACH_CLIPS_BASE_URL?.replace(
    /\/$/,
    ""
  );
  const demoCoachFallbacks: Record<string, string> = {
    CLIP_SLAYER_2SS: "/demo-assets/coach/CLIP_SLAYER_2SS.mp4",
    CLIP_WHJ_HYGIENE_24: "/demo-assets/coach/CLIP_WHJ_HYGIENE_24.mp4",
    CLIP_WHJ_DEFAULT: "/demo-assets/coach/CLIP_WHJ_DEFAULT.mp4",
  };
  const defaultDemoCoachMp4 = "/demo-assets/coach/CLIP_WHJ_HYGIENE_24.mp4";

  const usedCoachClips = new Map<string, CoachClipMeta>();

  function resolveDemoCoach(clipId?: string): CoachClipMeta | null {
    if (!clipId || !catalog[clipId]) return null;
    if (usedCoachClips.has(clipId)) return usedCoachClips.get(clipId)!;
    const base = catalog[clipId];
    const videoUrl = publicCoachBase
      ? `${publicCoachBase}/${clipId}.mp4`
      : demoCoachFallbacks[clipId] || defaultDemoCoachMp4;
    const hydrated: CoachClipMeta = {
      ...base,
      video_url: videoUrl,
    };
    usedCoachClips.set(clipId, hydrated);
    return hydrated;
  }

  for (const leak of report.executive_summary.top_leaks) {
    leak.coach_clip = resolveDemoCoach(leak.coach_clip_id);
  }

  for (const rd of report.rounds) {
    if (rd.round_number === 1 || rd.round_number === 4) {
      rd.buy_frame_url = `/demo-assets/hud/r0${rd.round_number}_buy_phase.jpg`;
      rd.minimap_strip_url = `/demo-assets/hud/r0${rd.round_number}_minimap_strip.jpg`;
    }
    for (const m of rd.moments) {
      // Every round's annotated telestrator PNG is bundled in /demo-assets/annotated/
      if (m.annotated_frame_path) {
        const fname = m.annotated_frame_path.split("/").pop();
        m.annotated_frame_url = `/demo-assets/annotated/${fname}`;
      }
      // Map gameplay & slowmo clips to 2 real bundled gameplay clips from this match
      const useR4Clip = rd.round_number >= 4;
      m.player_clip_url = useR4Clip
        ? "/demo-assets/player/r04_e02_clip.mp4"
        : "/demo-assets/player/r01_e02_clip.mp4";
      m.slowmo_clip_url = useR4Clip
        ? "/demo-assets/player/r04_e02_slowmo.mp4"
        : "/demo-assets/player/r01_e02_slowmo.mp4";
      m.coach_clip = resolveDemoCoach(m.coach_clip_id);
    }
  }

  for (const drill of report.practice_plan.drills) {
    drill.coach_clip = resolveDemoCoach(drill.coach_clip_id);
  }

  const bundledCoachClips = Array.from(usedCoachClips.values()).sort(
    (a, b) => a.coach.localeCompare(b.coach) || a.clip_id.localeCompare(b.clip_id)
  );

  return { report, bundledCoachClips };
}
