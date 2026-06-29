"use client";

import { ArrowRight, FileVideo, Upload, X } from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { toast } from "sonner";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { createProject, uploadVideo } from "@/lib/api";
import { cn } from "@/lib/utils";

const MAX_FILE_SIZE = 500 * 1024 * 1024;

export default function UploadPage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [projectName, setProjectName] = useState("");
  const [customInstruction, setCustomInstruction] = useState("");
  const [isProcessing, setIsProcessing] = useState(false);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const selectedFile = acceptedFiles[0];
    if (!selectedFile) return;

    if (selectedFile.size > MAX_FILE_SIZE) {
      toast.error("File is too large.");
      return;
    }

    setFile(selectedFile);
    setPreviewUrl(URL.createObjectURL(selectedFile));
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "video/*": [".mp4", ".mov", ".mkv", ".webm"] },
    maxFiles: 1,
  });

  const removeFile = () => {
    setFile(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
  };

  const startProcessing = async () => {
    if (!file) {
      toast.error("Select a video first.");
      return;
    }

    if (projectName.trim().length < 2) {
      toast.error("Add a project name.");
      return;
    }

    setIsProcessing(true);

    try {
      const project = await createProject({ name: projectName.trim() });
      const formData = new FormData();
      formData.append("project_id", project.id);
      formData.append("file", file);
      if (customInstruction.trim()) {
        formData.append("custom_instruction", customInstruction.trim());
      }

      const response = await uploadVideo(formData);
      toast.success("Processing started.");
      router.push(`/projects/${project.id}/processing?job=${response.job_id}`);
    } catch {
      toast.error("Upload failed.");
      setIsProcessing(false);
    }
  };

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-5xl space-y-6 p-6 md:p-8">
          <PageHeader title="Upload" />

          <div className="grid gap-4 lg:grid-cols-[1.4fr_0.8fr]">
            <Card>
              <CardContent className="p-4">
                {!file ? (
                  <div
                    {...getRootProps()}
                    className={cn(
                      "flex min-h-[360px] cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-white/[0.12] bg-white/[0.02] text-center transition",
                      isDragActive && "border-cyan-300 bg-cyan-300/5",
                    )}
                  >
                    <input {...getInputProps()} />
                    <Upload className="mb-3 h-8 w-8 text-slate-500" />
                    <p className="text-sm font-medium text-white">Drop video or select file</p>
                    <p className="mt-1 text-xs text-slate-500">MP4, MOV, MKV, WEBM up to 500MB</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    <div className="relative overflow-hidden rounded-lg bg-black">
                      <video src={previewUrl || ""} controls className="aspect-video w-full object-contain" />
                      <Button
                        type="button"
                        variant="secondary"
                        size="icon"
                        onClick={removeFile}
                        className="absolute right-3 top-3"
                      >
                        <X className="h-4 w-4" />
                      </Button>
                    </div>
                    <div className="flex items-center gap-3 rounded-lg border border-white/[0.08] bg-white/[0.03] p-3">
                      <FileVideo className="h-4 w-4 text-slate-500" />
                      <div className="min-w-0">
                        <p className="truncate text-sm text-white">{file.name}</p>
                        <p className="text-xs text-slate-500">{(file.size / (1024 * 1024)).toFixed(1)} MB</p>
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardContent className="space-y-4 p-4">
                <div className="space-y-2">
                  <Label htmlFor="projectName">Project</Label>
                  <Input
                    id="projectName"
                    value={projectName}
                    onChange={(event) => setProjectName(event.target.value)}
                    placeholder="Project name"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="instruction">Instruction</Label>
                  <Textarea
                    id="instruction"
                    value={customInstruction}
                    onChange={(event) => setCustomInstruction(event.target.value)}
                    placeholder="Optional"
                    className="min-h-28"
                  />
                </div>

                <Button onClick={startProcessing} disabled={!file || isProcessing} className="w-full">
                  {isProcessing ? "Uploading" : "Start"}
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
