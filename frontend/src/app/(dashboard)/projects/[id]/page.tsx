"use client";

import { FileVideo, Plus, Scissors } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { ClipCard } from "@/components/project/clip-card";
import { StatusBadge } from "@/components/project/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useClips } from "@/hooks/useClips";
import { useProject } from "@/hooks/useProjects";
import { formatDateTime, getLatestJob } from "@/lib/format";

export default function ProjectWorkspace() {
  const { id } = useParams<{ id: string }>();
  const projectQuery = useProject(id);
  const clipsQuery = useClips(id);
  const project = projectQuery.data;
  const clips = clipsQuery.data ?? [];

  if (projectQuery.isLoading) {
    return (
      <div className="p-6 md:p-8">
        <Skeleton className="h-40 rounded-lg" />
      </div>
    );
  }

  if (!project) {
    return (
      <div className="p-6 md:p-8">
        <Card>
          <CardContent className="p-4 text-sm text-slate-400">Project not found.</CardContent>
        </Card>
      </div>
    );
  }

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-6xl space-y-6 p-6 md:p-8">
          <PageHeader
            title={project.name}
            action={
              <Link href="/upload">
                <Button>
                  <Plus className="h-4 w-4" />
                  Upload
                </Button>
              </Link>
            }
          />

          <div className="grid gap-4 lg:grid-cols-[300px_1fr]">
            <Card>
              <CardContent className="space-y-4 p-4">
                <h2 className="text-sm font-medium text-slate-300">Sources</h2>
                {project.videos.length > 0 ? (
                  <div className="space-y-2">
                    {project.videos.map((video) => {
                      const latestJob = getLatestJob(video);
                      return (
                        <div key={video.id} className="rounded-lg border border-white/[0.08] p-3">
                          <div className="flex items-start gap-3">
                            <FileVideo className="mt-0.5 h-4 w-4 shrink-0 text-slate-500" />
                            <div className="min-w-0 flex-1">
                              <p className="truncate text-sm text-white">{video.filename}</p>
                              <p className="mt-1 text-xs text-slate-500">{formatDateTime(video.uploaded_at)}</p>
                            </div>
                          </div>
                          {latestJob ? (
                            <div className="mt-3">
                              <StatusBadge status={latestJob.status} />
                            </div>
                          ) : null}
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <p className="text-sm text-slate-500">No videos.</p>
                )}
              </CardContent>
            </Card>

            <section className="space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="flex items-center gap-2 text-sm font-medium text-slate-300">
                  <Scissors className="h-4 w-4 text-slate-500" />
                  Clips
                </h2>
                <span className="text-sm text-slate-500">{clips.length}</span>
              </div>

              {clipsQuery.isLoading ? (
                <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
                  {[1, 2, 3].map((item) => (
                    <Skeleton key={item} className="h-48 rounded-lg" />
                  ))}
                </div>
              ) : clips.length > 0 ? (
                <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
                  {clips.map((clip) => (
                    <ClipCard key={clip.id} clip={clip} projectId={project.id} showPreview />
                  ))}
                </div>
              ) : (
                <Card>
                  <CardContent className="p-4 text-sm text-slate-400">No clips yet.</CardContent>
                </Card>
              )}
            </section>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
