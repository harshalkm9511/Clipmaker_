"use client";

import { Bell, Key, Mail, Shield, User } from "lucide-react";

import { useAuth } from "@/app/context/AuthContext";
import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

const tabs = [
  { label: "Profile", icon: User, active: true },
  { label: "Notifications", icon: Bell },
  { label: "Security", icon: Shield },
  { label: "API keys", icon: Key },
];

export default function SettingsPage() {
  const { user } = useAuth();

  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-5xl space-y-6 p-6 md:p-8">
          <PageHeader title="Settings" />

          <div className="grid gap-4 md:grid-cols-[220px_1fr]">
            <Card>
              <CardContent className="space-y-1 p-2">
                {tabs.map((tab) => {
                  const Icon = tab.icon;
                  return (
                    <button
                      key={tab.label}
                      className={`flex h-10 w-full items-center gap-3 rounded-md px-3 text-left text-sm transition ${
                        tab.active
                          ? "bg-white/[0.08] text-white"
                          : "text-slate-400 hover:bg-white/[0.05] hover:text-white"
                      }`}
                    >
                      <Icon className="h-4 w-4" />
                      {tab.label}
                    </button>
                  );
                })}
              </CardContent>
            </Card>

            <Card>
              <CardContent className="space-y-5 p-4">
                <div className="flex items-center gap-3">
                  <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-white/[0.06] text-lg font-semibold text-white">
                    {user?.email?.charAt(0).toUpperCase() || "U"}
                  </div>
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-white">{user?.email || "User"}</p>
                    <p className="text-xs text-slate-500">Account</p>
                  </div>
                </div>

                <div className="grid gap-4 md:grid-cols-2">
                  <div className="space-y-2">
                    <Label htmlFor="firstName">First name</Label>
                    <Input id="firstName" placeholder="First name" />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="lastName">Last name</Label>
                    <Input id="lastName" placeholder="Last name" />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="email">Email</Label>
                  <div className="relative">
                    <Mail className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <Input id="email" value={user?.email || ""} disabled className="pl-9" />
                  </div>
                </div>

                <div className="flex justify-end">
                  <Button>Save</Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
