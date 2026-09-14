"use client";

import { Download, PlayCircle, Scissors, Trash2 } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { getClipPlaybackUrl } from "@/lib/api";
import { useDeleteClip } from "@/hooks/useClips";
import { formatClipLength } from "@/lib/format";
import { Clip } from "@/types/api";

export function ClipCard({
  clip,
  projectId,
  showPreview = false,
}: {
  clip: Clip;
  projectId?: string;
  showPreview?: boolean;
}) {
  const deleteClipMutation = useDeleteClip();
  const [error, setError] = useState<string | null>(null);

  const handleDelete = () => {
    if (!window.confirm("Delete this clip? This action cannot be undone.")) {
      return;
    }

    setError(null);
    deleteClipMutation.mutate(clip.id, {
      onError: () => setError("Could not delete clip."),
    });
  };

  return (
    <Card className="overflow-hidden">
      <div className="relative border-b border-white/[0.08] bg-black">
        {showPreview ? (
          <video
            controls
            preload="metadata"
            src={getClipPlaybackUrl(clip.id)}
            className="aspect-video w-full bg-black object-contain"
          />
        ) : (
          <div className="flex aspect-video items-center justify-center bg-white/[0.03]">
            <PlayCircle className="h-8 w-8 text-slate-600" />
          </div>
        )}
      </div>

      <CardContent className="space-y-4 p-4">
        <div className="flex items-center justify-between gap-2">
          <Badge className="capitalize">{clip.category}</Badge>
          <span className="text-xs text-slate-500">{formatClipLength(clip)}</span>
        </div>

        <p className="line-clamp-2 text-sm leading-6 text-slate-300">{clip.reason}</p>

        <div className="flex gap-2">
          <a href={getClipPlaybackUrl(clip.id)} download className="flex-1">
            <Button variant="secondary" className="w-full">
              <Download className="h-4 w-4" />
              Export
            </Button>
          </a>
          {projectId ? (
            <Link href={`/projects/${projectId}/editor?clip=${clip.id}`} className="flex-1">
              <Button variant="outline" className="w-full">
                <Scissors className="h-4 w-4" />
                Edit
              </Button>
            </Link>
          ) : null}
          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="Delete clip"
            disabled={deleteClipMutation.isPending}
            onClick={handleDelete}
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
        {deleteClipMutation.isPending ? <p className="text-xs text-slate-500">Deleting clip...</p> : null}
        {error ? <p className="text-xs text-rose-300">{error}</p> : null}
      </CardContent>
    </Card>
  );
}
