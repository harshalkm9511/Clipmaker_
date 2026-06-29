import { Clip, ProcessingJob, Project, Video } from "@/types/api";

export function formatDate(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(value));
}

export function formatDateTime(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));
}

export function formatSeconds(totalSeconds: number) {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = Math.max(0, Math.round(totalSeconds % 60));

  if (minutes >= 60) {
    const hours = Math.floor(minutes / 60);
    const remainingMinutes = minutes % 60;
    return `${hours}h ${remainingMinutes}m`;
  }

  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
}

export function formatClipLength(clip: Clip) {
  return formatSeconds(Math.max(0, clip.end_time - clip.start_time));
}

export function getStatusLabel(status: string) {
  return status.replaceAll("_", " ");
}

export function flattenProjectClips(projects: Project[]) {
  return projects.flatMap((project) =>
    project.videos.flatMap((video) =>
      video.jobs.flatMap((job) =>
        job.clips.map((clip) => ({
          clip,
          job,
          video,
          project,
        })),
      ),
    ),
  );
}

export function getLatestJob(video: Video) {
  return [...video.jobs].sort(
    (left, right) =>
      new Date(right.updated_at).getTime() - new Date(left.updated_at).getTime(),
  )[0];
}

export function getLatestProjectJob(project: Project): ProcessingJob | undefined {
  return [...project.videos.flatMap((video) => video.jobs)].sort(
    (left, right) =>
      new Date(right.updated_at).getTime() - new Date(left.updated_at).getTime(),
  )[0];
}

export function getProjectClipCount(project: Project) {
  return project.videos.reduce(
    (total, video) => total + video.jobs.reduce((sum, job) => sum + job.clips.length, 0),
    0,
  );
}
