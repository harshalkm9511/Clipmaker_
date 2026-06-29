"use client";

import {
  CreditCard,
  Folder,
  LayoutDashboard,
  Library,
  Settings,
  Upload,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { AppLogo } from "@/components/ui/app-logo";
import { cn } from "@/lib/utils";
import { useUiStore } from "@/stores/ui-store";

const routes = [
  { label: "Dashboard", icon: LayoutDashboard, href: "/dashboard" },
  { label: "Projects", icon: Folder, href: "/projects" },
  { label: "Upload", icon: Upload, href: "/upload" },
  { label: "Library", icon: Library, href: "/library" },
  { label: "Billing", icon: CreditCard, href: "/billing" },
  { label: "Settings", icon: Settings, href: "/settings" },
];

export const Sidebar = () => {
  const pathname = usePathname();
  const closeMobileSidebar = useUiStore((state) => state.closeMobileSidebar);

  return (
    <aside className="flex h-full w-full flex-col border-r border-white/[0.08] bg-[#070a11] text-white">
      <div className="border-b border-white/[0.08] px-5 py-4">
        <AppLogo href="/dashboard" />
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {routes.map((route) => {
          const Icon = route.icon;
          const isActive = pathname === route.href || pathname?.startsWith(`${route.href}/`);

          return (
            <Link
              key={route.href}
              href={route.href}
              onClick={closeMobileSidebar}
              className={cn(
                "flex h-10 items-center gap-3 rounded-lg px-3 text-sm text-slate-400 transition",
                isActive
                  ? "bg-white/[0.08] text-white"
                  : "hover:bg-white/[0.05] hover:text-slate-100",
              )}
            >
              <Icon className="h-4 w-4" />
              <span>{route.label}</span>
            </Link>
          );
        })}
      </nav>
    </aside>
  );
};
