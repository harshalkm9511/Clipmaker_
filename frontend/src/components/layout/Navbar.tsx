"use client";

import { LogOut, Menu, Search, User } from "lucide-react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/app/context/AuthContext";
import { AppLogo } from "@/components/ui/app-logo";
import { Button } from "@/components/ui/button";
import { useUiStore } from "@/stores/ui-store";

export const Navbar = () => {
  const { user, logout } = useAuth();
  const router = useRouter();
  const toggleMobileSidebar = useUiStore((state) => state.toggleMobileSidebar);

  const handleLogout = () => {
    logout();
    router.push("/");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-white/[0.08] bg-[#070a11]/95">
      <div className="flex h-14 items-center gap-3 px-4 md:px-6">
        <button
          onClick={toggleMobileSidebar}
          className="rounded-lg p-2 text-slate-300 transition hover:bg-white/[0.06] md:hidden"
          aria-label="Open navigation"
        >
          <Menu className="h-5 w-5" />
        </button>

        <div className="md:hidden">
          <AppLogo compact />
        </div>

        <div className="hidden h-9 w-full max-w-sm items-center gap-2 rounded-lg border border-white/[0.08] bg-white/[0.04] px-3 text-sm text-slate-500 md:flex">
          <Search className="h-4 w-4" />
          <span>Search</span>
        </div>

        <div className="ml-auto flex items-center gap-2">
          <div className="hidden items-center gap-2 text-sm text-slate-300 md:flex">
            <User className="h-4 w-4 text-slate-500" />
            <span>{user?.email || "User"}</span>
          </div>

          <Button variant="ghost" size="icon" onClick={handleLogout} title="Logout">
            <LogOut className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </header>
  );
};
