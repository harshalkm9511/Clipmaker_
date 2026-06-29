import type { Metadata } from "next";

import "./globals.css";

import { QueryProvider } from "@/providers/QueryProvider";

import { AuthProvider } from "./context/AuthContext";
import { Toaster } from "sonner";

export const metadata: Metadata = {
  title: "AI Video Clip SaaS",
  description: "Turn long-form videos into polished short-form clips with an AI-native workflow.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body
        className="min-h-screen bg-[var(--background)] font-sans text-[var(--foreground)] antialiased"
      >
        <QueryProvider>
          <AuthProvider>
            {children}
            <Toaster richColors position="top-right" />
          </AuthProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
