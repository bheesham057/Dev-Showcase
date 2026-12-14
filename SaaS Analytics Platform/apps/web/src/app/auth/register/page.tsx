"use client";

import * as React from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { AlertCircle, Mail, User } from "lucide-react";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { AuthCard } from "@/components/auth/AuthCard";
import { AuthInput } from "@/components/auth/AuthInput";
import { PasswordInput } from "@/components/auth/PasswordInput";
import { PasswordStrength } from "@/components/auth/PasswordStrength";
import { AuthButton } from "@/components/auth/AuthButton";
import { AuthFooter } from "@/components/auth/AuthFooter";
import { registerSchema, type RegisterInput } from "@/lib/validations/auth";
import type { AuthSubmissionResult } from "@/components/auth/types";

interface RegisterPageProps {
  /** Replace with real POST /api/auth/register handler */
  onRegisterSubmit?: (data: RegisterInput) => Promise<AuthSubmissionResult>;
}

export default function RegisterPage({ onRegisterSubmit }: RegisterPageProps) {
  const [feedback, setFeedback] = React.useState<AuthSubmissionResult | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<RegisterInput>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      fullName: "",
      email: "",
      password: "",
      confirmPassword: "",
      acceptTerms: false,
    },
  });

  const passwordValue = watch("password") ?? "";

  const onSubmit = async (values: RegisterInput) => {
    setFeedback(null);

    if (onRegisterSubmit) {
      const result = await onRegisterSubmit(values);
      setFeedback(result);
      return;
    }

    await new Promise((r) => setTimeout(r, 600));
    setFeedback({
      status: "simulated",
      message:
        "Frontend preview only: wire onRegisterSubmit to your account creation API.",
    });
  };

  return (
    <AuthLayout>
      <AuthCard
        title="Create your account"
        subtitle="Start analyzing product events and growth metrics in minutes."
        footer={
          <AuthFooter
            promptText="Already have an account?"
            linkLabel="Sign in"
            linkHref="/auth/login"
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
            label="Full Name"
            type="text"
            autoComplete="name"
            placeholder="Jordan Taylor"
            leadingIcon={<User className="h-4 w-4" />}
            error={errors.fullName?.message}
            {...register("fullName")}
          />

          <AuthInput
            label="Work Email"
            type="email"
            autoComplete="email"
            placeholder="jordan@company.com"
            leadingIcon={<Mail className="h-4 w-4" />}
            error={errors.email?.message}
            {...register("email")}
          />

          <PasswordInput
            label="Password"
            autoComplete="new-password"
            placeholder="Create a strong password"
            error={errors.password?.message}
            {...register("password")}
          />

          <PasswordStrength password={passwordValue} />

          <PasswordInput
            label="Confirm Password"
            autoComplete="new-password"
            placeholder="Re-enter your password"
            error={errors.confirmPassword?.message}
            {...register("confirmPassword")}
          />

          <div className="space-y-1 pt-0.5">
            <label className="inline-flex cursor-pointer items-start gap-2.5 text-xs text-[#94A3B8] select-none">
              <input
                type="checkbox"
                className="mt-0.5 h-4 w-4 rounded border-white/20 bg-[#0B1020] text-[#8B5CF6] focus:ring-2 focus:ring-[#8B5CF6]/30"
                {...register("acceptTerms")}
              />
              <span>
                I agree to the{" "}
                <Link href="/terms" className="text-[#8B5CF6] hover:underline">
                  Terms of Service
                </Link>{" "}
                and{" "}
                <Link href="/privacy" className="text-[#8B5CF6] hover:underline">
                  Privacy Policy
                </Link>
                .
              </span>
            </label>
            {errors.acceptTerms ? (
              <p role="alert" className="text-xs font-medium text-rose-400">
                {errors.acceptTerms.message}
              </p>
            ) : null}
          </div>

          <div className="pt-1">
            <AuthButton loading={isSubmitting} loadingText="Creating account...">
              Create Account
            </AuthButton>
          </div>
        </form>
      </AuthCard>
    </AuthLayout>
  );
}