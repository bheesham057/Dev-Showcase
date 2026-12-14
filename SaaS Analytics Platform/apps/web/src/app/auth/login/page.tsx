"use client";

import * as React from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { AlertCircle, Mail } from "lucide-react";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { AuthCard } from "@/components/auth/AuthCard";
import { AuthInput } from "@/components/auth/AuthInput";
import { PasswordInput } from "@/components/auth/PasswordInput";
import { AuthButton } from "@/components/auth/AuthButton";
import { SocialLoginButton } from "@/components/auth/SocialLoginButton";
import { AuthFooter } from "@/components/auth/AuthFooter";
import {
  loginSchema,
  type LoginInput,
  type LoginOutput,
} from "@/lib/validations/auth";
import type { AuthSubmissionResult } from "@/components/auth/types";

interface LoginPageProps {
  /** Replace with real POST /api/auth/login handler */
  onLoginSubmit?: (data: LoginInput) => Promise<AuthSubmissionResult>;
  /** Enable only when Google OAuth is configured in your environment */
  googleOAuthConfigured?: boolean;
  onGoogleLogin?: () => Promise<void> | void;
}

export default function LoginPage({
  onLoginSubmit,
  googleOAuthConfigured = false,
  onGoogleLogin,
}: LoginPageProps) {
  const [feedback, setFeedback] = React.useState<AuthSubmissionResult | null>(null);

const {
  register,
  handleSubmit,
  formState: { errors, isSubmitting },
} = useForm<LoginInput, unknown, LoginOutput>({
  resolver: zodResolver(loginSchema),
  defaultValues: {
    email: "",
    password: "",
    rememberMe: false,
  },
});

const onSubmit = async (values: LoginOutput) => {
    setFeedback(null);

    if (onLoginSubmit) {
      const result = await onLoginSubmit(values);
      setFeedback(result);
      return;
    }

    // Simulated preview state until real backend endpoint is connected
    await new Promise((r) => setTimeout(r, 600));
    setFeedback({
      status: "simulated",
      message:
        "Frontend preview only: connect onLoginSubmit to your authentication API to sign in.",
    });
  };

  return (
    <AuthLayout>
      <AuthCard
        title="Welcome back"
        subtitle="Sign in to access your analytics workspaces and reports."
        footer={
          <AuthFooter
            promptText="Don't have an account?"
            linkLabel="Create an account"
            linkHref="/auth/register"
          />
        }
      >
        <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
          {feedback ? (
            <div
              role="status"
              className={`flex items-start gap-2.5 rounded-xl border p-3.5 text-xs ${
                feedback.status === "error"
                  ? "border-rose-500/40 bg-rose-500/10 text-rose-300"
                  : "border-[#6366F1]/40 bg-[#6366F1]/10 text-[#C7D2FE]"
              }`}
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{feedback.message}</span>
            </div>
          ) : null}

          <AuthInput
            label="Work Email"
            type="email"
            autoComplete="email"
            placeholder="name@company.com"
            leadingIcon={<Mail className="h-4 w-4" />}
            error={errors.email?.message}
            {...register("email")}
          />

          <PasswordInput
            label="Password"
            autoComplete="current-password"
            placeholder="Enter your password"
            error={errors.password?.message}
            {...register("password")}
          />

          <div className="flex items-center justify-between pt-0.5">
            <label className="inline-flex cursor-pointer items-center gap-2 text-xs text-[#94A3B8] select-none">
              <input
                type="checkbox"
                className="h-4 w-4 rounded border-white/20 bg-[#0B1020] text-[#8B5CF6] focus:ring-2 focus:ring-[#8B5CF6]/30"
                {...register("rememberMe")}
              />
              <span>Remember me for 30 days</span>
            </label>

            <Link
              href="/auth/forgot-password"
              className="text-xs font-medium text-[#8B5CF6] transition-colors hover:text-[#A78BFA]"
            >
              Forgot password?
            </Link>
          </div>

          <div className="pt-1">
            <AuthButton loading={isSubmitting} loadingText="Signing in...">
              Sign In
            </AuthButton>
          </div>
        </form>

        <SocialLoginButton
          isConfigured={googleOAuthConfigured}
          onGoogleLogin={onGoogleLogin}
          disabled={isSubmitting}
        />
      </AuthCard>
    </AuthLayout>
  );
}