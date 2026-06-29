import { useQuery } from "@tanstack/react-query";
import { fetchJob } from "@/lib/api";

export function useProcessingStatus(jobId: string | null) {
  return useQuery({
    queryKey: ["job", jobId],
    queryFn: () => fetchJob(jobId!),
    enabled: !!jobId,
    // Poll every 3 seconds if job is not terminal
    refetchInterval: (query) => {
      const data = query.state.data;
      if (!data) return 3000;
      if (data.status === "completed" || data.status === "failed") {
        return false;
      }
      return 3000;
    },
  });
}
