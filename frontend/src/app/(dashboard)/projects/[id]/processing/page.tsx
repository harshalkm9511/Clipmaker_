"use client";

import { AlertTriangle, CheckCircle2, Loader2 } from "lucide-react";
import { useParams, useRouter, useSearchParams } from "next/navigation";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { StatusBadge } from "@/components/project/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useProcessingStatus } from "@/hooks/useProcessingStatus";

const statusProgress: Record<string, number> = {
  uploaded: 5,
  extracting_audio: 15,
  detecting_scenes: 30,
  transcribing: 45,
  pass_1_candidates: 55,
  pass_2_scoring: 68,
  pass_3_refinement: 78,
  pass_4_ranking: 88,
  clipping: 95,
  completed: 100,
  failed: 100,
};

export default function ProcessingPage() {
  const { id } = useParams<{ id: string }>();
  const searchParams = useSearchParams();
  const router = useRouter();
  const jobId = searchParams.get("job");
  const jobQuery = useProcessingStatus(jobId);
  const job = jobQuery.data;
  const progress = job ? statusProgress[job.status] ?? 10 : 0;
  const isCompleted = job?.status === "completed";
  const isFailed = job?.status === "failed";

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-3xl space-y-6 p-6 md:p-8">
          <PageHeader title="Processing" />

          <Card>
            <CardContent className="space-y-5 p-5">
              <div className="flex items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  {isCompleted ? (
                    <CheckCircle2 className="h-5 w-5 text-emerald-300" />
                  ) : isFailed ? (
                    <AlertTriangle className="h-5 w-5 text-rose-300" />
                  ) : (
                    <Loader2 className="h-5 w-5 animate-spin text-cyan-300" />
                  )}
                  <div>
                    <p className="text-sm font-medium text-white">{jobId || "Job"}</p>
                    <p className="mt-1 text-xs text-slate-500">{job?.status?.replaceAll("_", " ") || "Queued"}</p>
                  </div>
                </div>
                {job ? <StatusBadge status={job.status} /> : null}
              </div>

              <div className="h-2 overflow-hidden rounded-full bg-white/[0.06]">
                <div className="h-full bg-cyan-300 transition-all" style={{ width: `${progress}%` }} />
              </div>

              {isFailed && job?.error_message ? (
                <p className="rounded-lg border border-rose-500/20 bg-rose-500/10 p-3 text-sm text-rose-200">
                  {job.error_message}
                </p>
              ) : null}

              <div className="flex justify-end">
                <Button
                  onClick={() => router.push(`/projects/${id}`)}
                  disabled={!isCompleted}
                  variant={isCompleted ? "primary" : "secondary"}
                >
                  View clips
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </PageTransition>
  );
}
