export type Polarity = "mistake" | "good_play" | "missed_opportunity";
export type BuyVerdict = "Optimal" | "Acceptable" | "Suboptimal" | "Critical_Error";

export type SubmissionStatus =
  | "queued"
  | "downloading"
  | "extracting"
  | "analyzing"
  | "uploading"
  | "completed"
  | "failed";

export type SourceType = "youtube" | "gdrive" | "r2_upload";

export interface CoachClipMeta {
  clip_id: string;
  coach: string;
  title: string;
  source_url: string;
  start_sec: number;
  end_sec: number;
  duration_sec: number;
  local_path: string;
  r2_key?: string;
  video_url?: string;
  clip_type: "concept_explanation" | "drill_demo" | "pro_example" | "mistake_example";
  mistakes: string[];
  drills: string[];
  tags: string[];
  transcript_excerpt?: string;
  verified_ffprobe: boolean;
}

export interface TopLeak {
  mistake_id: string;
  title: string;
  occurrences: number;
  rounds_affected: number[];
  why_it_costs_rounds: string;
  fix_summary: string;
  coach_clip_id: string;
  coach_clip?: CoachClipMeta | null;
}

export interface CategoryScores {
  aim_hygiene: number;
  movement_peeking: number;
  positioning_angles: number;
  utility_usage: number;
  teamplay_macro: number;
  economy_decisions: number;
}

export interface ReportMoment {
  moment_id: string;
  timestamp_sec: number;
  polarity: Polarity;
  mistake_id?: string;
  category: string;
  headline: string;
  what_happened: string;
  why_it_mattered: string;
  better_choice: string;
  high_elo_approach: string;
  player_clip_path: string;
  slowmo_clip_path?: string;
  annotated_frame_path?: string;
  annotation_spec?: Record<string, unknown>;
  coach_clip_id?: string;
  // Hydrated signed/public URLs for browser playback
  player_clip_url?: string;
  slowmo_clip_url?: string | null;
  annotated_frame_url?: string | null;
  coach_clip?: CoachClipMeta | null;
}

export interface ReportRound {
  round_number: number;
  score_before?: string;
  side: string;
  outcome: string;
  buy_audit: {
    player_loadout: string;
    verdict: BuyVerdict;
    note: string;
  };
  round_summary: string;
  what_was_good: string[];
  moments: ReportMoment[];
  buy_frame_path?: string;
  minimap_strip_path?: string;
  buy_frame_url?: string | null;
  minimap_strip_url?: string | null;
}

export interface PracticeDrill {
  drill_id: string;
  name: string;
  why_assigned: string;
  duration_min: number;
  setup: string;
  protocol: string[];
  pass_benchmark: string;
  coach_clip_id: string;
  coach_clip?: CoachClipMeta | null;
}

export interface CoachingReport {
  match_meta: {
    match_id: string;
    player_label: string;
    source_url: string;
    map_name: string;
    agent_name: string;
    assessed_rank: string;
    rank_lens: string;
    rounds_analyzed: number;
    generated_at: string;
  };
  executive_summary: {
    overall_verdict: string;
    top_strengths: string[];
    top_leaks: TopLeak[];
    category_scores: CategoryScores;
  };
  rounds: ReportRound[];
  practice_plan: {
    daily_minutes: number;
    focus_statement: string;
    drills: PracticeDrill[];
  };
}

export interface ProfileRow {
  id: string;
  email: string | null;
  display_name: string | null;
  avatar_url: string | null;
  riot_id: string | null;
  default_rank: string;
  role: "user" | "admin";
  weekly_quota: number;
  created_at: string;
}

export interface SubmissionRow {
  id: string;
  user_id: string;
  source_type: SourceType;
  source_url: string;
  r2_raw_upload_key: string | null;
  player_rank: string;
  agent_hint: string | null;
  map_hint: string | null;
  clip_window: string | null;
  notes: string | null;
  status: SubmissionStatus;
  worker_id: string | null;
  attempt_count: number;
  error_message: string | null;
  report_json: CoachingReport | null;
  r2_asset_prefix: string | null;
  html_export_r2_key: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  queue_position?: number | null;
}

export interface WorkerHeartbeatRow {
  worker_id: string;
  hostname: string | null;
  agent_backend: string | null;
  status: string;
  jobs_processed: number;
  last_message: string | null;
  last_seen_at: string;
}
