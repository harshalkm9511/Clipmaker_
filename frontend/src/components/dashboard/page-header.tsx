import { ReactNode } from "react";

import { cn } from "@/lib/utils";

export function PageHeader({
  title,
  action,
  className,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  action?: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "flex items-center justify-between gap-4",
        className,
      )}
    >
      <h1 className="text-xl font-semibold text-white md:text-2xl">{title}</h1>
      {action ? <div className="shrink-0">{action}</div> : null}
    </div>
  );
}
