export interface User {
  id: string;
  email: string;
  full_name?: string;
  avatar_url?: string;
  created_at: string;
  subscription_plan: SubscriptionPlan;
  credits: UsageCredits;
}

export type SubscriptionPlan = "free" | "pro" | "enterprise";

export interface UsageCredits {
  total: number;
  remaining: number;
  used: number;
  reset_at: string;
}

export interface Transcript {
  id: string;
  video_id: string;
  text: string;
  segments: TranscriptSegment[];
  language: string;
  created_at: string;
}

export interface TranscriptSegment {
  start: number;
  end: number;
  text: string;
  speaker?: string;
}

export interface Moment {
  id: string;
  video_id: string;
  start_time: number;
  end_time: number;
  score: number;
  label: string;
  description: string;
  category: string;
  emotion_score: number;
}

export interface Clip {
  id: string;
  job_id: string;
  video_id: string;
  title: string;
  category: string;
  score: number;
  virality_score: number;
  emotion_score: number;
  start_time: number;
  end_time: number;
  reason: string;
  file_path?: string | null;
  thumbnail_url?: string | null;
  created_at: string;
  status: "ready" | "rendering" | "failed";
}

export type JobStatus = "queued" | "extracting_audio" | "transcribing" | "detecting_scenes" | "analyzing_emotions" | "scoring_moments" | "generating_clips" | "completed" | "failed";

export interface ProcessingJob {
  id: string;
  video_id: string;
  status: JobStatus;
  progress: number;
  error_message?: string | null;
  created_at: string;
  updated_at: string;
  custom_instruction?: string | null;
  clips: Clip[];
}

export interface Video {
  id: string;
  filename: string;
  project_id: string;
  duration: number;
  size_bytes: number;
  uploaded_at: string;
  jobs: ProcessingJob[];
  transcript?: Transcript;
}

export interface Project {
  id: string;
  name: string;
  user_id: string;
  created_at: string;
  videos: Video[];
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface UploadResponse {
  message: string;
  job_id: string;
  video_id: string;
}

export interface ProjectInput {
  name: string;
}

export interface RegisterInput {
  email: string;
  password: string;
}

export interface LoginInput {
  email: string;
  password: string;
}
