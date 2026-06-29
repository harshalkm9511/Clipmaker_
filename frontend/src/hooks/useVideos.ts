import { useMutation, useQueryClient } from "@tanstack/react-query";
import { uploadVideo } from "@/lib/api";

export function useUploadVideo() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (formData: FormData) => uploadVideo(formData),
    onSuccess: () => {
      // Invalidate projects to show the new video link
      queryClient.invalidateQueries({ queryKey: ["projects"] });
      queryClient.invalidateQueries({ queryKey: ["project"] });
    },
  });
}
