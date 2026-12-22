import { S3Client, GetObjectCommand, PutObjectCommand } from "@aws-sdk/client-s3";
import { getSignedUrl } from "@aws-sdk/s3-request-presigner";
import type { CoachClipMeta, CoachingReport } from "./types";

export function isR2Configured(): boolean {
  return Boolean(
    process.env.R2_ACCOUNT_ID &&
      process.env.R2_ACCESS_KEY_ID &&
      process.env.R2_SECRET_ACCESS_KEY &&
      process.env.R2_BUCKET_NAME
  );
}

function getR2Client(): S3Client {
  const accountId = process.env.R2_ACCOUNT_ID!;
  return new S3Client({
    region: "auto",
    // The browser supplies the body after the server signs the PUT.
    requestChecksumCalculation: "WHEN_REQUIRED",
    endpoint: `https://${accountId}.r2.cloudflarestorage.com`,
    credentials: {
      accessKeyId: process.env.R2_ACCESS_KEY_ID!,
      secretAccessKey: process.env.R2_SECRET_ACCESS_KEY!,
    },
  });
}

export async function presignR2GetUrl(
  objectKey: string,
  expiresInSeconds = 7200
): Promise<string> {
  if (!objectKey) return "";
  if (
    objectKey.startsWith("http://") ||
    objectKey.startsWith("https://") ||
    objectKey.startsWith("/")
  ) {
    return objectKey;
  }
  if (!isR2Configured()) {
    return "";
  }
  const client = getR2Client();
  const cmd = new GetObjectCommand({
    Bucket: process.env.R2_BUCKET_NAME!,
    Key: objectKey,
  });
  return getSignedUrl(client, cmd, { expiresIn: expiresInSeconds });
}

export async function presignR2PutUrl(params: {
  objectKey: string;
  contentType: string;
  expiresInSeconds?: number;
}): Promise<string> {
  if (!isR2Configured()) {
    throw new Error("Cloudflare R2 credentials are not configured on the server.");
  }
  const client = getR2Client();
  const cmd = new PutObjectCommand({
    Bucket: process.env.R2_BUCKET_NAME!,
    Key: params.objectKey,
    ContentType: params.contentType,
  });
  return getSignedUrl(client, cmd, {
    expiresIn: params.expiresInSeconds ?? 900,
  });
}

export async function resolveCoachClipUrl(clipId: string): Promise<string> {
  const publicBase = process.env.R2_PUBLIC_COACH_CLIPS_BASE_URL?.replace(/\/$/, "");
  const r2Key = `coach-clips/${clipId}.mp4`;
  if (publicBase) {
    return `${publicBase}/${clipId}.mp4`;
  }
  return presignR2GetUrl(r2Key, 7200);
}

/**
 * Hydrates a stored report_json with 2-hour presigned R2 GET URLs for every
 * private player clip, slow-mo clip, annotated PNG, round HUD image, and
 * matched coach clip so user footage never requires a public bucket.
 */
export async function hydrateReportMediaUrls(
  rawReport: CoachingReport,
  clipsCatalog: Record<string, CoachClipMeta>
): Promise<{
  report: CoachingReport;
  bundledCoachClips: CoachClipMeta[];
}> {
  const report: CoachingReport = structuredClone(rawReport);
  const coachClipCache = new Map<string, CoachClipMeta>();

  async function hydrateCoachClip(clipId?: string): Promise<CoachClipMeta | null> {
    if (!clipId) return null;
    if (coachClipCache.has(clipId)) {
      return coachClipCache.get(clipId)!;
    }
    const baseMeta = clipsCatalog[clipId];
    if (!baseMeta) return null;
    const videoUrl = baseMeta.video_url || (await resolveCoachClipUrl(clipId));
    const hydrated: CoachClipMeta = {
      ...baseMeta,
      r2_key: `coach-clips/${clipId}.mp4`,
      video_url: videoUrl,
    };
    coachClipCache.set(clipId, hydrated);
    return hydrated;
  }

  for (const leak of report.executive_summary.top_leaks) {
    leak.coach_clip = await hydrateCoachClip(leak.coach_clip_id);
  }

  for (const rd of report.rounds) {
    if (rd.buy_frame_path) {
      rd.buy_frame_url = await presignR2GetUrl(rd.buy_frame_path, 7200);
    }
    if (rd.minimap_strip_path) {
      rd.minimap_strip_url = await presignR2GetUrl(rd.minimap_strip_path, 7200);
    }
    for (const m of rd.moments) {
      m.player_clip_url = await presignR2GetUrl(m.player_clip_path, 7200);
      m.slowmo_clip_url = m.slowmo_clip_path
        ? await presignR2GetUrl(m.slowmo_clip_path, 7200)
        : null;
      m.annotated_frame_url = m.annotated_frame_path
        ? await presignR2GetUrl(m.annotated_frame_path, 7200)
        : null;
      m.coach_clip = await hydrateCoachClip(m.coach_clip_id);
    }
  }

  for (const drill of report.practice_plan.drills) {
    drill.coach_clip = await hydrateCoachClip(drill.coach_clip_id);
  }

  const bundledCoachClips = Array.from(coachClipCache.values()).sort((a, b) =>
    a.coach.localeCompare(b.coach) || a.clip_id.localeCompare(b.clip_id)
  );

  return { report, bundledCoachClips };
}
