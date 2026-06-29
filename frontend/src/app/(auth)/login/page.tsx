"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowRight, LogIn } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useAuth } from "@/app/context/AuthContext";
import { AppLogo } from "@/components/ui/app-logo";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Spinner } from "@/components/ui/spinner";
import { fetchCurrentUser, loginRequest, setAuthToken } from "@/lib/api";

const loginSchema = z.object({
  email: z.string().email("Enter a valid email address."),
  password: z.string().min(8, "Password must be at least 8 characters."),
});

type LoginFormValues = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuth();
  const form = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  });

  const loginMutation = useMutation({
    mutationFn: async (values: LoginFormValues) => {
      const response = await loginRequest(values);
      const token = response.access_token;
      
      // We MUST set the token BEFORE fetching the user, 
      // because fetchCurrentUser relies on the token being in localStorage
      // for its axios interceptor.
      setAuthToken(token);
      
      try {
        const user = await fetchCurrentUser();
        return { token, user };
      } catch (error) {
        // If fetching the user fails, we should still have the token
        // but maybe we want to handle this differently.
        // For now, let's re-throw so it hits onError.
        throw error;
      }
    },
    onSuccess: ({ token, user }) => {
      // The token is already set, but login() might do other things like updating context state
      login(token, user);
      router.push("/dashboard");
    },
    onError: () => {
      form.setError("root", {
        message: "Incorrect email or password.",
      });
    },
  });

  const onSubmit = form.handleSubmit((values) => loginMutation.mutate(values));

  return (
    <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} className="w-full max-w-md">
      <Card className="rounded-[2rem]">
        <CardHeader className="pb-4">
          <AppLogo />
          <div className="pt-4">
            <CardTitle className="text-3xl">Welcome back</CardTitle>
            <CardDescription className="mt-2">
              Sign in to review projects, uploads, and clip processing status.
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
              <div className="flex items-center justify-between">
                <Label htmlFor="password">Password</Label>
                <Link href="/forgot-password" className="text-sm text-cyan-200 hover:text-cyan-100">
                  Forgot password?
                </Link>
              </div>
              <Input id="password" type="password" placeholder="Enter your password" {...form.register("password")} />
              {form.formState.errors.password ? (
                <p className="text-sm text-rose-300">{form.formState.errors.password.message}</p>
              ) : null}
            </div>

            <Button type="submit" className="w-full" size="lg" disabled={loginMutation.isPending}>
              {loginMutation.isPending ? <Spinner className="border-slate-950/20 border-t-slate-950" /> : <LogIn className="h-4 w-4" />}
              Sign in
            </Button>
          </form>

          <div className="mt-6 rounded-2xl border border-white/[0.08] bg-white/[0.04] px-4 py-3 text-sm text-slate-300">
            Need a workspace first?{" "}
            <Link href="/signup" className="font-semibold text-white hover:text-cyan-100">
              Create an account
            </Link>
            <ArrowRight className="ml-1 inline h-4 w-4" />
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}
