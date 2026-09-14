"use client";

import { Film, Folder, Scissors, Trash2 } from "lucide-react";
import Link from "next/link";
import { useState, type MouseEvent } from "react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useDeleteProject } from "@/hooks/useProjects";
import { formatDate, getLatestProjectJob, getProjectClipCount } from "@/lib/format";
import { Project } from "@/types/api";

import { StatusBadge } from "./status-badge";

export function ProjectCard({ project }: { project: Project }) {
  const latestJob = getLatestProjectJob(project);
  const clipCount = getProjectClipCount(project);
  const deleteProjectMutation = useDeleteProject();
  const [error, setError] = useState<string | null>(null);

  const handleDelete = (event: MouseEvent<HTMLButtonElement>) => {
    event.preventDefault();
    event.stopPropagation();
    if (!window.confirm("Delete this project and all its clips? This action cannot be undone.")) {
      return;
    }

    setError(null);
    deleteProjectMutation.mutate(project.id, {
      onError: () => setError("Could not delete project."),
    });
  };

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
            <div className="flex items-center gap-2">
              {latestJob ? <StatusBadge status={latestJob.status} /> : <Badge>No jobs</Badge>}
              <Button
                type="button"
                variant="ghost"
                size="icon"
                aria-label={`Delete ${project.name}`}
                disabled={deleteProjectMutation.isPending}
                onClick={handleDelete}
              >
                <Trash2 className="h-4 w-4" />
              </Button>
            </div>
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
          {deleteProjectMutation.isPending ? <p className="text-xs text-slate-500">Deleting project...</p> : null}
          {error ? <p className="text-xs text-rose-300">{error}</p> : null}
        </CardContent>
      </Card>
    </Link>
  );
}
