"use client";

import { ChevronLeft, Download, Smartphone, Square, Type } from "lucide-react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { getClipPlaybackUrl } from "@/lib/api";
import { useClips } from "@/hooks/useClips";
import { cn } from "@/lib/utils";

const ratios = ["9:16", "1:1", "16:9"];

export default function ClipEditorPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const searchParams = useSearchParams();
  const clipId = searchParams.get("clip");
  const clipsQuery = useClips(id);
  const clip = clipsQuery.data?.find((item) => item.id === clipId) ?? clipsQuery.data?.[0];
  const [aspectRatio, setAspectRatio] = useState("9:16");
  const [caption, setCaption] = useState("");

  return (
    <div className="grid h-full grid-rows-[56px_1fr] bg-[#05070d]">
      <header className="flex items-center justify-between border-b border-white/[0.08] px-4">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="icon" onClick={() => router.back()}>
            <ChevronLeft className="h-4 w-4" />
          </Button>
          <div>
            <h1 className="text-sm font-medium text-white">Editor</h1>
            <p className="text-xs text-slate-500">{clip?.category || "Clip"}</p>
          </div>
        </div>
        {clip ? (
          <a href={getClipPlaybackUrl(clip.id)} download>
            <Button>
              <Download className="h-4 w-4" />
              Export
            </Button>
          </a>
        ) : null}
      </header>

      <div className="grid min-h-0 gap-4 p-4 lg:grid-cols-[1fr_280px]">
        <main className="flex min-h-0 items-center justify-center overflow-hidden rounded-lg border border-white/[0.08] bg-black">
          {clip ? (
            <video
              controls
              src={getClipPlaybackUrl(clip.id)}
              className={cn(
                "max-h-full max-w-full object-contain",
                aspectRatio === "9:16" && "aspect-[9/16]",
                aspectRatio === "1:1" && "aspect-square",
                aspectRatio === "16:9" && "aspect-video",
              )}
            />
          ) : (
            <p className="text-sm text-slate-500">No clip selected.</p>
          )}
        </main>

        <aside className="space-y-4 overflow-y-auto">
          <Card>
            <CardContent className="space-y-3 p-4">
              <Label>Format</Label>
              <div className="grid grid-cols-3 gap-2">
                {ratios.map((ratio) => (
                  <Button
                    key={ratio}
                    variant={aspectRatio === ratio ? "primary" : "secondary"}
                    size="sm"
                    onClick={() => setAspectRatio(ratio)}
                  >
                    {ratio === "9:16" ? <Smartphone className="h-4 w-4" /> : <Square className="h-4 w-4" />}
                    {ratio}
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="space-y-3 p-4">
              <Label htmlFor="caption">Caption</Label>
              <div className="relative">
                <Type className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <Input
                  id="caption"
                  value={caption}
                  onChange={(event) => setCaption(event.target.value)}
                  placeholder="Caption text"
                  className="pl-9"
                />
              </div>
            </CardContent>
          </Card>

          {clip ? (
            <Card>
              <CardContent className="space-y-2 p-4 text-sm">
                <div className="flex justify-between text-slate-400">
                  <span>Score</span>
                  <span className="text-white">{clip.score}/10</span>
                </div>
                <div className="flex justify-between text-slate-400">
                  <span>Start</span>
                  <span className="text-white">{clip.start_time.toFixed(1)}s</span>
                </div>
                <div className="flex justify-between text-slate-400">
                  <span>End</span>
                  <span className="text-white">{clip.end_time.toFixed(1)}s</span>
                </div>
              </CardContent>
            </Card>
          ) : null}
        </aside>
      </div>
    </div>
  );
}
