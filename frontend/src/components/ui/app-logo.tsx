import { Scissors, Sparkles } from "lucide-react";
import Link from "next/link";

import { cn } from "@/lib/utils";

export function AppLogo({
  className,
  href = "/",
  compact = false,
}: {
  className?: string;
  href?: string;
  compact?: boolean;
}) {
  return (
    <Link href={href} className={cn("inline-flex items-center gap-3", className)}>
      <div className="relative flex h-11 w-11 items-center justify-center rounded-2xl border border-cyan-300/30 bg-cyan-400/15 text-cyan-200 shadow-lg shadow-cyan-500/20">
        <Scissors className="h-5 w-5" />
        <Sparkles className="absolute -right-1 -top-1 h-3.5 w-3.5 text-amber-300" />
      </div>
      {!compact ? (
        <div className="flex flex-col">
          <span className="text-sm font-semibold uppercase tracking-[0.32em] text-cyan-200/80">
            AI Video
          </span>
          <span className="text-lg font-bold text-white">Clip SaaS</span>
        </div>
      ) : null}
    </Link>
  );
}
