"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { useAuth } from "@/app/context/AuthContext";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { Spinner } from "@/components/ui/spinner";
import { useUiStore } from "@/stores/ui-store";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { isAuthenticated, loading } = useAuth();
  const router = useRouter();
  const mobileSidebarOpen = useUiStore((state) => state.mobileSidebarOpen);
  const closeMobileSidebar = useUiStore((state) => state.closeMobileSidebar);

  useEffect(() => {
    if (!loading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, loading, router]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
        return;
      }
      if (e.key.toLowerCase() === "u") router.push("/upload");
      if (e.key.toLowerCase() === "l") router.push("/library");
      if (e.key.toLowerCase() === "d") router.push("/dashboard");
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [router]);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#05070d]">
        <Spinner className="h-8 w-8 border-cyan-200/20 border-t-cyan-200" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className="flex h-screen overflow-hidden bg-[#05070d]">
      {/* Fixed Sidebar for Desktop */}
      <div className="fixed inset-y-0 z-40 hidden w-64 md:flex">
        <Sidebar />
      </div>

      {/* Mobile Sidebar Overlay */}
      {mobileSidebarOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <button
            className="absolute inset-0 bg-slate-950/70 backdrop-blur-sm"
            onClick={closeMobileSidebar}
          />
          <div className="absolute inset-y-0 left-0 w-[84vw] max-w-sm shadow-[20px_0_40px_rgba(0,0,0,0.5)]">
            <Sidebar />
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <main className="relative flex h-full flex-1 flex-col overflow-hidden md:pl-64">
        <Navbar />
        {/* Page Container: This fills the remaining height and prevents body scroll */}
        <div className="flex-1 overflow-hidden relative">
          {children}
        </div>
      </main>
    </div>
  );
}
