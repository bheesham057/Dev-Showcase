"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { CheckCircle2, Mail } from "lucide-react";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { AuthCard } from "@/components/auth/AuthCard";
import { AuthInput } from "@/components/auth/AuthInput";
import { AuthButton } from "@/components/auth/AuthButton";
import { AuthFooter } from "@/components/auth/AuthFooter";
import {
  forgotPasswordSchema,
  type ForgotPasswordInput,
} from "@/lib/validations/auth";
import type { AuthSubmissionResult } from "@/components/auth/types";

interface ForgotPasswordPageProps {
  /** Replace with real POST /api/auth/forgot-password handler */
  onForgotPasswordSubmit?: (
    data: ForgotPasswordInput
  ) => Promise<AuthSubmissionResult>;
}

export default function ForgotPasswordPage({
  onForgotPasswordSubmit,
}: ForgotPasswordPageProps) {
  const [submittedEmail, setSubmittedEmail] = React.useState<string | null>(null);
  const [statusMessage, setStatusMessage] = React.useState<string | null>(null);
  const [isError, setIsError] = React.useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ForgotPasswordInput>({
    resolver: zodResolver(forgotPasswordSchema),
    defaultValues: { email: "" },
  });

  const onSubmit = async (values: ForgotPasswordInput) => {
    setIsError(false);
    setStatusMessage(null);

    if (onForgotPasswordSubmit) {
      const res = await onForgotPasswordSubmit(values);
      if (res.status === "error") {
        setIsError(true);
        setStatusMessage(res.message);
        return;
      }
      setSubmittedEmail(values.email);
      setStatusMessage(
        res.message ??
          "If an account matches that address, a reset link has been dispatched."
      );
      return;
    }

    await new Promise((r) => setTimeout(r, 500));
    setSubmittedEmail(values.email);
    setStatusMessage(
      "Simulated preview: connect onForgotPasswordSubmit to send real password reset emails."
    );
  };

  return (
    <AuthLayout>
      <AuthCard
        title="Reset your password"
        subtitle="Enter your email address and we will send instructions to reset your password."
        footer={
          <AuthFooter
            promptText="Remembered your password?"
            linkLabel="Back to sign in"
            linkHref="/auth/login"
          />
        }
      >
        {submittedEmail && !isError ? (
          <div className="space-y-4">
            <div className="rounded-xl border border-[#10B981]/35 bg-[#10B981]/10 p-4 text-sm text-[#F8FAFC]">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[#10B981]" />
                <div className="space-y-1">
                  <p className="font-medium text-[#10B981]">
                    Reset request recorded
                  </p>
                  <p className="text-xs leading-relaxed text-[#94A3B8]">
                    Target email:{" "}
                    <span className="font-medium text-[#F8FAFC]">
                      {submittedEmail}
                    </span>
                  </p>
                  {statusMessage ? (
                    <p className="pt-1 text-xs text-[#C7D2FE]">{statusMessage}</p>
                  ) : null}
                </div>
              </div>
            </div>

            <AuthButton
              type="button"
              variant="secondary"
              onClick={() => {
                setSubmittedEmail(null);
                setStatusMessage(null);
              }}
            >
              Try another email
            </AuthButton>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
            {isError && statusMessage ? (
              <div
                role="alert"
                className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3.5 text-xs text-rose-300"
              >
                {statusMessage}
              </div>
            ) : null}

            <AuthInput
              label="Email Address"
              type="email"
              autoComplete="email"
              placeholder="name@company.com"
              leadingIcon={<Mail className="h-4 w-4" />}
              error={errors.email?.message}
              {...register("email")}
            />

            <AuthButton loading={isSubmitting} loadingText="Sending link...">
              Send Reset Link
            </AuthButton>
          </form>
        )}
      </AuthCard>
    </AuthLayout>
  );
}