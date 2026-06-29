"use client";

import { Search } from "lucide-react";
import { useParams } from "next/navigation";
import { useState } from "react";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { ClipCard } from "@/components/project/clip-card";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { useClips } from "@/hooks/useClips";

export default function ClipResultsPage() {
  const { id } = useParams<{ id: string }>();
  const [searchQuery, setSearchQuery] = useState("");
  const clipsQuery = useClips(id);
  const clips = clipsQuery.data ?? [];

  const filteredClips = clips.filter((clip) =>
    `${clip.category} ${clip.reason}`.toLowerCase().includes(searchQuery.toLowerCase()),
  );

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-6xl space-y-6 p-6 md:p-8">
          <PageHeader title="Clips" />

          <div className="relative w-full md:w-72">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
            <Input
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
              placeholder="Search"
              className="pl-9"
            />
          </div>

          {clipsQuery.isLoading ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {[1, 2, 3].map((item) => (
                <Skeleton key={item} className="h-48 rounded-lg" />
              ))}
            </div>
          ) : filteredClips.length > 0 ? (
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {filteredClips.map((clip) => (
                <ClipCard key={clip.id} clip={clip} projectId={id} showPreview />
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="p-4 text-sm text-slate-400">No clips found.</CardContent>
            </Card>
          )}
        </div>
      </div>
    </PageTransition>
  );
}
