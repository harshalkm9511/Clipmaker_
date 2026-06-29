import { Film, Folder, Scissors } from "lucide-react";
import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { formatDate, getLatestProjectJob, getProjectClipCount } from "@/lib/format";
import { Project } from "@/types/api";

import { StatusBadge } from "./status-badge";

export function ProjectCard({ project }: { project: Project }) {
  const latestJob = getLatestProjectJob(project);
  const clipCount = getProjectClipCount(project);

  return (
    <Link href={`/projects/${project.id}`}>
      <Card className="h-full transition hover:border-white/20 hover:bg-white/[0.055]">
        <CardContent className="space-y-4 p-4">
          <div className="flex items-start justify-between gap-3">
            <div className="flex min-w-0 items-center gap-3">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-white/[0.06] text-slate-300">
                <Folder className="h-4 w-4" />
              </div>
              <div className="min-w-0">
                <h3 className="truncate text-sm font-medium text-white">{project.name}</h3>
                <p className="mt-1 text-xs text-slate-500">{formatDate(project.created_at)}</p>
              </div>
            </div>
            {latestJob ? <StatusBadge status={latestJob.status} /> : <Badge>No jobs</Badge>}
          </div>

          <div className="flex gap-4 text-xs text-slate-400">
            <span className="inline-flex items-center gap-1.5">
              <Film className="h-3.5 w-3.5" />
              {project.videos.length} videos
            </span>
            <span className="inline-flex items-center gap-1.5">
              <Scissors className="h-3.5 w-3.5" />
              {clipCount} clips
            </span>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
