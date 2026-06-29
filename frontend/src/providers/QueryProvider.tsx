"use client";

import { QueryClientProvider } from "@tanstack/react-query";
import { ReactNode, useState } from "react";
import { queryClient as globalQueryClient } from "@/lib/query-client";

export function QueryProvider({ children }: { children: ReactNode }) {
  // We use the singleton client from lib/api
  const [queryClient] = useState(() => globalQueryClient);

  return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>;
}
