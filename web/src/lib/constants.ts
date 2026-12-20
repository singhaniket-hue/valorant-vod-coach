export const APP_URL =
  process.env.NEXT_PUBLIC_APP_URL?.replace(/\/$/, "") ||
  "https://valorantvod.duvera.app";

export const VALORANT_RANKS = [
  "Iron",
  "Bronze",
  "Silver",
  "Gold",
  "Platinum",
  "Diamond",
  "Ascendant",
  "Immortal",
  "Radiant",
] as const;

export const VALORANT_AGENTS = [
  "Auto-Detect from HUD",
  "Astra",
  "Breach",
  "Brimstone",
  "Chamber",
  "Clove",
  "Cypher",
  "Deadlock",
  "Fade",
  "Gekko",
  "Harbor",
  "Iso",
  "Jett",
  "KAY/O",
  "Killjoy",
  "Neon",
  "Omen",
  "Phoenix",
  "Raze",
  "Reyna",
  "Sage",
  "Skye",
  "Sova",
  "Tejo",
  "Viper",
  "Vyse",
  "Waylay",
  "Yoru",
] as const;

export const VALORANT_MAPS = [
  "Auto-Detect from HUD",
  "Corrode",
  "Abyss",
  "Ascent",
  "Bind",
  "Breeze",
  "Fracture",
  "Haven",
  "Icebox",
  "Lotus",
  "Pearl",
  "Split",
  "Sunset",
] as const;

export const MAX_DIRECT_UPLOAD_BYTES = 500 * 1024 * 1024; // 500 MB
export const ALLOWED_VIDEO_CONTENT_TYPES = [
  "video/mp4",
  "video/x-matroska",
  "video/quicktime",
  "video/webm",
] as const;

const YOUTUBE_URL_RE =
  /^https?:\/\/(?:www\.|m\.)?(?:youtube\.com\/(?:watch\?v=|live\/|shorts\/)|youtu\.be\/)[\w-]{8,}/i;

const GDRIVE_URL_RE =
  /^https?:\/\/drive\.google\.com\/(?:file\/d\/[\w-]{10,}|open\?id=[\w-]{10,}|uc\?.*id=[\w-]{10,})/i;

const CLIP_WINDOW_RE =
  /^\s*((?:\d{1,2}:)?\d{1,2}:\d{2})\s*-\s*((?:\d{1,2}:)?\d{1,2}:\d{2})\s*$/;

export function isValidYoutubeUrl(url: string): boolean {
  return YOUTUBE_URL_RE.test(url.trim());
}

export function isValidGdriveUrl(url: string): boolean {
  return GDRIVE_URL_RE.test(url.trim());
}

export function parseClipWindowSeconds(windowStr: string): { start: number; end: number } | null {
  const m = windowStr.match(CLIP_WINDOW_RE);
  if (!m) return null;
  const toSec = (s: string) => {
    const parts = s.split(":").map(Number);
    if (parts.some((n) => Number.isNaN(n))) return -1;
    if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2];
    return parts[0] * 60 + parts[1];
  };
  const start = toSec(m[1]);
  const end = toSec(m[2]);
  if (start < 0 || end <= start) return null;
  return { start, end };
}

export function isValidClipWindow(windowStr?: string | null): boolean {
  if (!windowStr || !windowStr.trim()) return true;
  const parsed = parseClipWindowSeconds(windowStr);
  if (!parsed) return false;
  // Max 25 minutes slice window per worker safety cap
  return parsed.end - parsed.start >= 30 && parsed.end - parsed.start <= 1500;
}

export function formatTimestamp(seconds: number): string {
  const total = Math.max(0, Math.round(seconds));
  const hrs = Math.floor(total / 3600);
  const mins = Math.floor((total % 3600) / 60);
  const secs = total % 60;
  if (hrs > 0) {
    return `${String(hrs).padStart(2, "0")}:${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  }
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}
