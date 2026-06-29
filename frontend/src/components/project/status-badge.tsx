import { Badge } from "@/components/ui/badge";
import { getStatusLabel } from "@/lib/format";

const statusStyles: Record<string, string> = {
  uploaded: "border-slate-400/20 bg-slate-400/10 text-slate-200",
  extracting_audio: "border-cyan-400/20 bg-cyan-400/10 text-cyan-100",
  detecting_scenes: "border-sky-400/20 bg-sky-400/10 text-sky-100",
  transcribing: "border-indigo-400/20 bg-indigo-400/10 text-indigo-100",
  analyzing: "border-violet-400/20 bg-violet-400/10 text-violet-100",
  clipping: "border-amber-400/20 bg-amber-400/10 text-amber-100",
  completed: "border-emerald-400/20 bg-emerald-400/10 text-emerald-100",
  failed: "border-rose-400/20 bg-rose-400/10 text-rose-100",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <Badge className={statusStyles[status] ?? "border-white/10 bg-white/10 text-white"}>
      {getStatusLabel(status)}
    </Badge>
  );
}
