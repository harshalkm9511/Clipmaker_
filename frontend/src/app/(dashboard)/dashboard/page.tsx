"use client";

import { FileVideo, FolderKanban, Plus, Scissors } from "lucide-react";
import Link from "next/link";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { StatCard } from "@/components/dashboard/stat-card";
import { ProjectCard } from "@/components/project/project-card";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useProjects } from "@/hooks/useProjects";
import { getProjectClipCount } from "@/lib/format";

export default function DashboardPage() {
  const projectsQuery = useProjects();
  const projects = projectsQuery.data ?? [];
  const videoCount = projects.reduce((total, project) => total + project.videos.length, 0);
  const clipCount = projects.reduce((total, project) => total + getProjectClipCount(project), 0);
  const recentProjects = projects.slice(0, 6);

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-6xl space-y-6 p-6 md:p-8">
          <PageHeader
            title="Dashboard"
            action={
              <Link href="/upload">
                <Button>
                  <Plus className="h-4 w-4" />
                  New upload
                </Button>
              </Link>
            }
          />

          <div className="grid gap-3 sm:grid-cols-3">
            <StatCard label="Projects" value={`${projects.length}`} icon={FolderKanban} />
            <StatCard label="Videos" value={`${videoCount}`} icon={FileVideo} />
            <StatCard label="Clips" value={`${clipCount}`} icon={Scissors} />
          </div>

          <section className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-medium text-slate-300">Recent projects</h2>
              <Link href="/projects" className="text-sm text-slate-500 hover:text-white">
                View all
              </Link>
            </div>

            {projectsQuery.isLoading ? (
              <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
                {[1, 2, 3].map((item) => (
                  <Skeleton key={item} className="h-40 rounded-lg" />
                ))}
              </div>
            ) : recentProjects.length > 0 ? (
              <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
                {recentProjects.map((project) => (
                  <ProjectCard key={project.id} project={project} />
                ))}
              </div>
            ) : (
              <Card>
                <CardContent className="flex items-center justify-between p-4">
                  <p className="text-sm text-slate-400">No projects yet.</p>
                  <Link href="/upload">
                    <Button size="sm">Upload video</Button>
                  </Link>
                </CardContent>
              </Card>
            )}
          </section>
        </div>
      </div>
    </PageTransition>
  );
}
