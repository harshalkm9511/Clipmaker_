"use client";

import { Check, CreditCard } from "lucide-react";

import { PageHeader } from "@/components/dashboard/page-header";
import { PageTransition } from "@/components/dashboard/page-transition";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

const plans = [
  { name: "Starter", price: "$9", active: false, features: ["10 credits", "720p exports", "Watermark"] },
  { name: "Pro", price: "$29", active: true, features: ["100 credits", "1080p exports", "No watermark"] },
];

export default function BillingPage() {
  return (
    <PageTransition>
      <div className="h-full overflow-y-auto">
        <div className="mx-auto max-w-4xl space-y-6 p-6 md:p-8">
          <PageHeader title="Billing" />

          <Card>
            <CardContent className="flex flex-col gap-4 p-4 md:flex-row md:items-center md:justify-between">
              <div>
                <p className="text-sm font-medium text-white">Pro</p>
                <p className="mt-1 text-sm text-slate-500">55 credits remaining</p>
              </div>
              <Button variant="secondary">
                <CreditCard className="h-4 w-4" />
                Manage
              </Button>
            </CardContent>
          </Card>

          <div className="grid gap-3 md:grid-cols-2">
            {plans.map((plan) => (
              <Card key={plan.name} className={plan.active ? "border-cyan-300/30" : undefined}>
                <CardContent className="space-y-5 p-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <h2 className="text-base font-medium text-white">{plan.name}</h2>
                      <p className="mt-2 text-2xl font-semibold text-white">
                        {plan.price}
                        <span className="text-sm font-normal text-slate-500">/mo</span>
                      </p>
                    </div>
                    {plan.active ? <span className="text-xs text-cyan-200">Active</span> : null}
                  </div>

                  <div className="space-y-2">
                    {plan.features.map((feature) => (
                      <p key={feature} className="flex items-center gap-2 text-sm text-slate-400">
                        <Check className="h-4 w-4 text-slate-500" />
                        {feature}
                      </p>
                    ))}
                  </div>

                  <Button variant={plan.active ? "secondary" : "outline"} className="w-full">
                    {plan.active ? "Current plan" : "Select"}
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
