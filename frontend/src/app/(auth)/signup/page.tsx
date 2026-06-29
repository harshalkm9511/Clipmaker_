"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowRight, UserPlus } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { AppLogo } from "@/components/ui/app-logo";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Spinner } from "@/components/ui/spinner";
import { registerRequest } from "@/lib/api";

const signupSchema = z
  .object({
    email: z.string().email("Enter a valid email address."),
    password: z.string().min(8, "Password must be at least 8 characters."),
    confirmPassword: z.string().min(8, "Confirm your password."),
  })
  .refine((values) => values.password === values.confirmPassword, {
    message: "Passwords do not match.",
    path: ["confirmPassword"],
  });

type SignupFormValues = z.infer<typeof signupSchema>;

export default function SignupPage() {
  const router = useRouter();
  const form = useForm<SignupFormValues>({
    resolver: zodResolver(signupSchema),
    defaultValues: {
      email: "",
      password: "",
      confirmPassword: "",
    },
  });

  const signupMutation = useMutation({
    mutationFn: async ({ email, password }: SignupFormValues) =>
      registerRequest({
        email,
        password,
      }),
    onSuccess: () => {
      router.push("/login?registered=true");
    },
    onError: () => {
      form.setError("root", {
        message: "We could not create your account. Try a different email.",
      });
    },
  });

  const onSubmit = form.handleSubmit((values) => signupMutation.mutate(values));

  return (
    <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} className="w-full max-w-md">
      <Card className="rounded-[2rem]">
        <CardHeader className="pb-4">
          <AppLogo />
          <div className="pt-4">
            <CardTitle className="text-3xl">Create your workspace</CardTitle>
            <CardDescription className="mt-2">
              Set up your account and start turning long-form recordings into short-form clip systems.
            </CardDescription>
          </div>
        </CardHeader>
        <CardContent>
          <form onSubmit={onSubmit} className="space-y-5">
            {form.formState.errors.root ? (
              <div className="rounded-2xl border border-rose-400/20 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
                {form.formState.errors.root.message}
              </div>
            ) : null}

            <div className="space-y-2">
              <Label htmlFor="email">Email address</Label>
              <Input id="email" type="email" placeholder="name@company.com" {...form.register("email")} />
              {form.formState.errors.email ? (
                <p className="text-sm text-rose-300">{form.formState.errors.email.message}</p>
              ) : null}
            </div>

            <div className="space-y-2">
              <Label htmlFor="password">Password</Label>
              <Input id="password" type="password" placeholder="At least 8 characters" {...form.register("password")} />
              {form.formState.errors.password ? (
                <p className="text-sm text-rose-300">{form.formState.errors.password.message}</p>
              ) : null}
            </div>

            <div className="space-y-2">
              <Label htmlFor="confirmPassword">Confirm password</Label>
              <Input id="confirmPassword" type="password" placeholder="Repeat your password" {...form.register("confirmPassword")} />
              {form.formState.errors.confirmPassword ? (
                <p className="text-sm text-rose-300">{form.formState.errors.confirmPassword.message}</p>
              ) : null}
            </div>

            <Button type="submit" className="w-full" size="lg" disabled={signupMutation.isPending}>
              {signupMutation.isPending ? <Spinner className="border-slate-950/20 border-t-slate-950" /> : <UserPlus className="h-4 w-4" />}
              Create account
            </Button>
          </form>

          <div className="mt-6 rounded-2xl border border-white/[0.08] bg-white/[0.04] px-4 py-3 text-sm text-slate-300">
            Already have an account?{" "}
            <Link href="/login" className="font-semibold text-white hover:text-cyan-100">
              Sign in
            </Link>
            <ArrowRight className="ml-1 inline h-4 w-4" />
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}
