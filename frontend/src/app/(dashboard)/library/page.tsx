"use client";

import { Folder, Scissors, Search } from "lucide-react";
import { useState } from "react";
import type { LucideIcon } from "lucide-react";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { ClipCard } from "@/components/project/clip-card";
import { ProjectCard } from "@/components/project/project-card";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { useClips } from "@/hooks/useClips";
import { useProjects } from "@/hooks/useProjects";
import { cn } from "@/lib/utils";

type LibraryTab = "projects" | "clips";

export default function LibraryPage() {
  const [activeTab, setActiveTab] = useState<LibraryTab>("projects");
  const [searchQuery, setSearchQuery] = useState("");
  const projectsQuery = useProjects();
  const clipsQuery = useClips();

  const projects = projectsQuery.data ?? [];
  const clips = clipsQuery.data ?? [];

  const filteredProjects = projects.filter((project) =>
    project.name.toLowerCase().includes(searchQuery.toLowerCase()),
  );
  const filteredClips = clips.filter((clip) =>
    `${clip.category} ${clip.reason}`.toLowerCase().includes(searchQuery.toLowerCase()),
  );

  const isLoading = projectsQuery.isLoading || clipsQuery.isLoading;

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-6xl space-y-6 p-6 md:p-8">
          <PageHeader title="Library" />

          <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
            <div className="flex rounded-lg border border-white/[0.08] bg-white/[0.03] p-1">
              <TabButton
                active={activeTab === "projects"}
                icon={Folder}
                label={`Projects ${projects.length}`}
                onClick={() => setActiveTab("projects")}
              />
              <TabButton
                active={activeTab === "clips"}
                icon={Scissors}
                label={`Clips ${clips.length}`}
                onClick={() => setActiveTab("clips")}
              />
            </div>

            <div className="relative w-full md:w-72">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
              <Input
                value={searchQuery}
                onChange={(event) => setSearchQuery(event.target.value)}
                placeholder="Search"
                className="pl-9"
              />
            </div>
          </div>

          {isLoading ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {[1, 2, 3, 4, 5, 6].map((item) => (
                <Skeleton key={item} className="h-40 rounded-lg" />
              ))}
            </div>
          ) : activeTab === "projects" && filteredProjects.length > 0 ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {filteredProjects.map((project) => (
                <ProjectCard key={project.id} project={project} />
              ))}
            </div>
          ) : activeTab === "clips" && filteredClips.length > 0 ? (
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {filteredClips.map((clip) => (
                <ClipCard key={clip.id} clip={clip} projectId="" showPreview />
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="p-4 text-sm text-slate-400">No items found.</CardContent>
            </Card>
          )}
        </div>
      </div>
    </PageTransition>
  );
}

function TabButton({
  active,
  icon: Icon,
  label,
  onClick,
}: {
  active: boolean;
  icon: LucideIcon;
  label: string;
  onClick: () => void;
}) {
  return (
    <Button
      variant="ghost"
      size="sm"
      onClick={onClick}
      className={cn(active && "bg-white/[0.08] text-white")}
    >
      <Icon className="h-4 w-4" />
      {label}
    </Button>
  );
}
