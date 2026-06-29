"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { motion } from "framer-motion";
import { ArrowLeft, CheckCircle2, KeyRound } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { AppLogo } from "@/components/ui/app-logo";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Spinner } from "@/components/ui/spinner";

const forgotPasswordSchema = z.object({
  email: z.string().email("Enter a valid email address."),
});

type ForgotPasswordFormValues = z.infer<typeof forgotPasswordSchema>;

export default function ForgotPasswordPage() {
  const [submittedEmail, setSubmittedEmail] = useState<string | null>(null);
  const form = useForm<ForgotPasswordFormValues>({
    resolver: zodResolver(forgotPasswordSchema),
    defaultValues: {
      email: "",
    },
  });

  const onSubmit = form.handleSubmit(async (values) => {
    await new Promise((resolve) => setTimeout(resolve, 1200));
    setSubmittedEmail(values.email);
  });

  return (
    <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} className="w-full max-w-md">
      <Card className="rounded-[2rem]">
        <CardHeader className="pb-4">
          <AppLogo />
          <div className="pt-4">
            <CardTitle className="text-3xl">Reset your password</CardTitle>
            <CardDescription className="mt-2">
              We do not have a backend reset flow yet, but this screen is ready for the production hook-up.
            </CardDescription>
          </div>
        </CardHeader>
        <CardContent>
          {submittedEmail ? (
            <div className="space-y-5">
              <div className="rounded-[1.5rem] border border-emerald-400/20 bg-emerald-500/10 p-5 text-center">
                <CheckCircle2 className="mx-auto h-9 w-9 text-emerald-200" />
                <p className="mt-3 text-sm leading-6 text-emerald-100">
                  Reset instructions would be sent to <span className="font-semibold text-white">{submittedEmail}</span>.
                </p>
              </div>
              <Link href="/login">
                <Button variant="secondary" className="w-full">
                  <ArrowLeft className="h-4 w-4" />
                  Back to login
                </Button>
              </Link>
            </div>
          ) : (
            <form onSubmit={onSubmit} className="space-y-5">
              <div className="space-y-2">
                <Label htmlFor="email">Email address</Label>
                <Input id="email" type="email" placeholder="name@company.com" {...form.register("email")} />
                {form.formState.errors.email ? (
                  <p className="text-sm text-rose-300">{form.formState.errors.email.message}</p>
                ) : null}
              </div>

              <Button type="submit" className="w-full" size="lg" disabled={form.formState.isSubmitting}>
                {form.formState.isSubmitting ? <Spinner className="border-slate-950/20 border-t-slate-950" /> : <KeyRound className="h-4 w-4" />}
                Send reset instructions
              </Button>
            </form>
          )}

          {!submittedEmail ? (
            <div className="mt-6">
              <Link href="/login" className="inline-flex items-center gap-2 text-sm text-slate-300 hover:text-white">
                <ArrowLeft className="h-4 w-4" />
                Back to sign in
              </Link>
            </div>
          ) : null}
        </CardContent>
      </Card>
    </motion.div>
  );
}
