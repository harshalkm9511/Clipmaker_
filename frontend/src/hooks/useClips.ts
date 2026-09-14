import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { deleteClip, fetchClips, updateClip } from "@/lib/api";
import { Clip } from "@/types/api";

export function useClips(projectId?: string) {
  return useQuery({
    queryKey: ["clips", projectId],
    queryFn: () => fetchClips(projectId),
  });
}

export function useUpdateClip() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, updates }: { id: string; updates: Partial<Clip> }) => updateClip(id, updates),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["clips"] });
      queryClient.invalidateQueries({ queryKey: ["project"] });
    },
  });
}

export function useDeleteClip() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: string) => deleteClip(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["clips"] });
      queryClient.invalidateQueries({ queryKey: ["project"] });
    },
  });
}
