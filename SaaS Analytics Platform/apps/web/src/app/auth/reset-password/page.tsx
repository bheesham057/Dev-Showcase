"use client";

import * as React from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { CheckCircle2 } from "lucide-react";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { AuthCard } from "@/components/auth/AuthCard";
import { PasswordInput } from "@/components/auth/PasswordInput";
import { PasswordStrength } from "@/components/auth/PasswordStrength";
import { AuthButton } from "@/components/auth/AuthButton";
import { AuthFooter } from "@/components/auth/AuthFooter";
import {
  resetPasswordSchema,
  type ResetPasswordInput,
} from "@/lib/validations/auth";
import type { AuthSubmissionResult } from "@/components/auth/types";

interface ResetPasswordPageProps {
  /** Reset token passed from URL query or server page */
  token?: string;
  /** Replace with real POST /api/auth/reset-password handler */
  onResetPasswordSubmit?: (
    data: ResetPasswordInput & { token?: string }
  ) => Promise<AuthSubmissionResult>;
}

export default function ResetPasswordPage({
  token,
  onResetPasswordSubmit,
}: ResetPasswordPageProps) {
  const [completed, setCompleted] = React.useState(false);
  const [errorMessage, setErrorMessage] = React.useState<string | null>(null);
  const [note, setNote] = React.useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<ResetPasswordInput>({
    resolver: zodResolver(resetPasswordSchema),
    defaultValues: {
      password: "",
      confirmPassword: "",
    },
  });

  const newPassword = watch("password") ?? "";

  const onSubmit = async (values: ResetPasswordInput) => {
    setErrorMessage(null);
    setNote(null);

    if (onResetPasswordSubmit) {
      const res = await onResetPasswordSubmit({ ...values, token });
      if (res.status === "error") {
        setErrorMessage(res.message);
        return;
      }
      setNote(res.message ?? null);
      setCompleted(true);
      return;
    }

    await new Promise((r) => setTimeout(r, 600));
    setNote(
      "Simulated preview only: connect onResetPasswordSubmit to persist password changes."
    );
    setCompleted(true);
  };

  return (
    <AuthLayout>
      <AuthCard
        title="Set a new password"
        subtitle="Choose a strong password that you have not used on this workspace."
        footer={
          <AuthFooter
            promptText="Need a new reset link?"
            linkLabel="Request again"
            linkHref="/forgot-password"
          />
        }
      >
        {completed ? (
          <div className="space-y-4">
            <div className="rounded-xl border border-[#10B981]/35 bg-[#10B981]/10 p-4 text-sm text-[#F8FAFC]">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[#10B981]" />
                <div className="space-y-1">
                  <p className="font-medium text-[#10B981]">
                    Password reset flow complete
                  </p>
                  {note ? <p className="text-xs text-[#94A3B8]">{note}</p> : null}
                </div>
              </div>
            </div>

            <Link
              href="/login"
              className="inline-flex h-11 w-full items-center justify-center rounded-xl bg-gradient-to-r from-[#8B5CF6] to-[#6366F1] px-4 text-sm font-semibold text-white shadow-lg shadow-[#8B5CF6]/25 transition hover:brightness-110"
            >
              Return to Sign In
            </Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
            {errorMessage ? (
              <div
                role="alert"
                className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3.5 text-xs text-rose-300"
              >
                {errorMessage}
              </div>
            ) : null}

            <PasswordInput
              label="New Password"
              autoComplete="new-password"
              placeholder="Enter new password"
              error={errors.password?.message}
              {...register("password")}
            />

            <PasswordStrength password={newPassword} />

            <PasswordInput
              label="Confirm New Password"
              autoComplete="new-password"
              placeholder="Re-enter new password"
              error={errors.confirmPassword?.message}
              {...register("confirmPassword")}
            />

            <div className="pt-1">
              <AuthButton loading={isSubmitting} loadingText="Updating...">
                Update Password
              </AuthButton>
            </div>
          </form>
        )}
      </AuthCard>
    </AuthLayout>
  );
}