"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { FolderPlus, Search } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { ProjectCard } from "@/components/project/project-card";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { useCreateProject, useProjects } from "@/hooks/useProjects";

const projectSchema = z.object({
  name: z.string().min(2, "Use at least 2 characters."),
});

type ProjectFormValues = z.infer<typeof projectSchema>;

export default function ProjectsPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const projectsQuery = useProjects();
  const createProjectMutation = useCreateProject();
  const form = useForm<ProjectFormValues>({
    resolver: zodResolver(projectSchema),
    defaultValues: { name: "" },
  });

  const projects = projectsQuery.data ?? [];
  const filteredProjects = projects.filter((project) =>
    project.name.toLowerCase().includes(searchQuery.toLowerCase()),
  );

  const onSubmit = form.handleSubmit((values) => {
    createProjectMutation.mutate(values, {
      onSuccess: () => form.reset(),
      onError: () => form.setError("root", { message: "Could not create project." }),
    });
  });

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-6xl space-y-6 p-6 md:p-8">
          <PageHeader title="Projects" />

          <Card>
            <CardContent className="grid gap-3 p-4 md:grid-cols-[1fr_auto]">
              <form onSubmit={onSubmit} className="flex gap-2">
                <Input placeholder="Project name" {...form.register("name")} />
                <Button type="submit" disabled={createProjectMutation.isPending}>
                  <FolderPlus className="h-4 w-4" />
                  Create
                </Button>
              </form>
              <div className="relative min-w-64">
                <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <Input
                  value={searchQuery}
                  onChange={(event) => setSearchQuery(event.target.value)}
                  placeholder="Search"
                  className="pl-9"
                />
              </div>
            </CardContent>
          </Card>

          {form.formState.errors.name || form.formState.errors.root ? (
            <p className="text-sm text-rose-300">
              {form.formState.errors.name?.message || form.formState.errors.root?.message}
            </p>
          ) : null}

          {projectsQuery.isLoading ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {[1, 2, 3, 4, 5, 6].map((item) => (
                <Skeleton key={item} className="h-32 rounded-lg" />
              ))}
            </div>
          ) : filteredProjects.length > 0 ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {filteredProjects.map((project) => (
                <ProjectCard key={project.id} project={project} />
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="p-4 text-sm text-slate-400">No projects found.</CardContent>
            </Card>
          )}
        </div>
      </div>
    </PageTransition>
  );
}
