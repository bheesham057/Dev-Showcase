"use client";

import * as React from "react";
import { CheckCircle2, MailCheck, RefreshCw, ShieldAlert } from "lucide-react";
import { AuthLayout } from "@/components/auth/AuthLayout";
import { AuthCard } from "@/components/auth/AuthCard";
import { VerificationCodeInput } from "@/components/auth/VerificationCodeInput";
import { AuthButton } from "@/components/auth/AuthButton";
import { AuthFooter } from "@/components/auth/AuthFooter";
import { verifyEmailSchema } from "@/lib/validations/auth";
import type { AuthSubmissionResult } from "@/components/auth/types";

interface VerifyEmailPageProps {
  email?: string;
  cooldownSeconds?: number;
  /** Replace with real POST /api/auth/verify-email handler */
  onVerifyCodeSubmit?: (code: string) => Promise<AuthSubmissionResult>;
  /** Replace with real POST /api/auth/resend-verification handler */
  onResendCode?: () => Promise<AuthSubmissionResult>;
}

export default function VerifyEmailPage({
  email = "team@company.com",
  cooldownSeconds = 60,
  onVerifyCodeSubmit,
  onResendCode,
}: VerifyEmailPageProps) {
  const [code, setCode] = React.useState("");
  const [fieldError, setFieldError] = React.useState<string | undefined>();
  const [bannerError, setBannerError] = React.useState<string | null>(null);
  const [verifiedNote, setVerifiedNote] = React.useState<string | null>(null);
  const [isVerified, setIsVerified] = React.useState(false);
  const [submitting, setSubmitting] = React.useState(false);
  const [resending, setResending] = React.useState(false);
  const [secondsLeft, setSecondsLeft] = React.useState(cooldownSeconds);

  React.useEffect(() => {
    if (secondsLeft <= 0) return;
    const timer = window.setInterval(() => {
      setSecondsLeft((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => window.clearInterval(timer);
  }, [secondsLeft]);

  const handleVerify = async (e: React.FormEvent) => {
    e.preventDefault();
    setFieldError(undefined);
    setBannerError(null);

    const parsed = verifyEmailSchema.safeParse({ code });
    if (!parsed.success) {
      setFieldError(parsed.error.issues[0]?.message ?? "Invalid 6-digit code");
      return;
    }

    setSubmitting(true);
    try {
      if (onVerifyCodeSubmit) {
        const res = await onVerifyCodeSubmit(parsed.data.code);
        if (res.status === "error") {
          setBannerError(res.message);
          return;
        }
        setVerifiedNote(res.message ?? "Email verification confirmed.");
        setIsVerified(true);
        return;
      }

      // Simulated preview response until backend OTP verification is wired
      await new Promise((r) => setTimeout(r, 500));
      setVerifiedNote(
        "Simulated preview only: connect onVerifyCodeSubmit to verify real OTP codes."
      );
      setIsVerified(true);
    } finally {
      setSubmitting(false);
    }
  };

  const handleResend = async () => {
    if (secondsLeft > 0 || resending) return;
    setBannerError(null);
    setResending(true);
    try {
      if (onResendCode) {
        const res = await onResendCode();
        if (res.status === "error") {
          setBannerError(res.message);
          return;
        }
      } else {
        await new Promise((r) => setTimeout(r, 400));
      }
      setSecondsLeft(cooldownSeconds);
    } finally {
      setResending(false);
    }
  };

  return (
    <AuthLayout>
      <AuthCard
        title="Verify your email"
        subtitle="Enter the 6-digit code sent to verify your workspace account."
        footer={
          <AuthFooter
            promptText="Wrong email address?"
            linkLabel="Back to sign in"
            linkHref="/login"
          />
        }
      >
        <div className="mb-5 flex items-center gap-3 rounded-xl border border-white/10 bg-[#0B1020]/70 p-3.5">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#8B5CF6]/15 text-[#8B5CF6]">
            <MailCheck className="h-5 w-5" />
          </div>
          <div className="min-w-0">
            <p className="text-xs text-[#94A3B8]">Verification code sent to</p>
            <p className="truncate text-sm font-medium text-[#F8FAFC]">{email}</p>
          </div>
        </div>

        {isVerified ? (
          <div className="space-y-4">
            <div className="rounded-xl border border-[#10B981]/35 bg-[#10B981]/10 p-4 text-sm text-[#F8FAFC]">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[#10B981]" />
                <div className="space-y-1">
                  <p className="font-medium text-[#10B981]">
                    Verification step completed
                  </p>
                  {verifiedNote ? (
                    <p className="text-xs text-[#94A3B8]">{verifiedNote}</p>
                  ) : null}
                </div>
              </div>
            </div>

            <AuthButton
              type="button"
              variant="secondary"
              onClick={() => {
                setIsVerified(false);
                setCode("");
              }}
            >
              Verify Another Code
            </AuthButton>
          </div>
        ) : (
          <form onSubmit={handleVerify} noValidate className="space-y-5">
            {bannerError ? (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-xl border border-rose-500/40 bg-rose-500/10 p-3.5 text-xs text-rose-300"
              >
                <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{bannerError}</span>
              </div>
            ) : null}

            <VerificationCodeInput
              value={code}
              onChange={(val) => {
                setCode(val);
                if (fieldError) setFieldError(undefined);
                if (bannerError) setBannerError(null);
              }}
              disabled={submitting}
              error={fieldError}
            />

            <AuthButton loading={submitting} loadingText="Verifying code...">
              Verify Email
            </AuthButton>

            <div className="flex items-center justify-between pt-1 text-xs text-[#94A3B8]">
              <span>
                {secondsLeft > 0
                  ? `Resend available in ${secondsLeft}s`
                  : "Didn't receive the code?"}
              </span>

              <button
                type="button"
                onClick={handleResend}
                disabled={secondsLeft > 0 || resending}
                className="inline-flex items-center gap-1.5 font-medium text-[#8B5CF6] transition-colors hover:text-[#A78BFA] disabled:cursor-not-allowed disabled:text-[#94A3B8]/50"
              >
                <RefreshCw
                  className={`h-3.5 w-3.5 ${resending ? "animate-spin" : ""}`}
                />
                <span>{resending ? "Sending..." : "Resend code"}</span>
              </button>
            </div>
          </form>
        )}
      </AuthCard>
    </AuthLayout>
  );
}