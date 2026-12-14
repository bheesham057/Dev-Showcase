"use client";

import * as React from "react";

interface VerificationCodeInputProps {
  value: string;
  onChange: (code: string) => void;
  disabled?: boolean;
  error?: string;
}

const CODE_LENGTH = 6;

export function VerificationCodeInput({
  value,
  onChange,
  disabled = false,
  error,
}: VerificationCodeInputProps) {
  const inputsRef = React.useRef<Array<HTMLInputElement | null>>([]);
  const digits = Array.from({ length: CODE_LENGTH }, (_, idx) => value[idx] ?? "");

  const focusIndex = (idx: number) => {
    const clamped = Math.max(0, Math.min(CODE_LENGTH - 1, idx));
    inputsRef.current[clamped]?.focus();
  };

  const handleChange = (idx: number, raw: string) => {
    const cleaned = raw.replace(/\D/g, "");
    if (!cleaned) {
      const next = [...digits];
      next[idx] = "";
      onChange(next.join(""));
      return;
    }

    if (cleaned.length > 1) {
      const pasted = cleaned.slice(0, CODE_LENGTH).split("");
      const next = Array.from({ length: CODE_LENGTH }, (_, i) => pasted[i] ?? "");
      onChange(next.join(""));
      focusIndex(Math.min(pasted.length, CODE_LENGTH - 1));
      return;
    }

    const next = [...digits];
    next[idx] = cleaned;
    onChange(next.join(""));
    if (idx < CODE_LENGTH - 1) {
      focusIndex(idx + 1);
    }
  };

  const handleKeyDown = (
    idx: number,
    e: React.KeyboardEvent<HTMLInputElement>
  ) => {
    if (e.key === "Backspace" && !digits[idx] && idx > 0) {
      focusIndex(idx - 1);
    } else if (e.key === "ArrowLeft" && idx > 0) {
      focusIndex(idx - 1);
    } else if (e.key === "ArrowRight" && idx < CODE_LENGTH - 1) {
      focusIndex(idx + 1);
    }
  };

  const handlePaste = (e: React.ClipboardEvent<HTMLInputElement>) => {
    e.preventDefault();
    const text = e.clipboardData.getData("text").replace(/\D/g, "").slice(0, CODE_LENGTH);
    if (!text) return;
    onChange(text);
    focusIndex(Math.min(text.length, CODE_LENGTH - 1));
  };

  return (
    <div className="space-y-2">
      <div
        role="group"
        aria-label="Six-digit verification code"
        className="grid grid-cols-6 gap-2 sm:gap-2.5"
      >
        {digits.map((digit, idx) => (
          <input
            key={idx}
            ref={(el) => {
              inputsRef.current[idx] = el;
            }}
            type="text"
            inputMode="numeric"
            autoComplete={idx === 0 ? "one-time-code" : "off"}
            maxLength={1}
            value={digit}
            disabled={disabled}
            aria-label={`Digit ${idx + 1}`}
            aria-invalid={Boolean(error)}
            onChange={(e) => handleChange(idx, e.target.value)}
            onKeyDown={(e) => handleKeyDown(idx, e)}
            onPaste={handlePaste}
            className={`h-12 w-full rounded-xl border bg-[#0B1020]/85 text-center font-mono text-lg font-semibold text-[#F8FAFC] transition-colors focus:outline-none focus:ring-2 disabled:cursor-not-allowed disabled:opacity-50 sm:h-14 ${
              error
                ? "border-rose-500/80 focus:border-rose-500 focus:ring-rose-500/20"
                : "border-white/10 hover:border-white/20 focus:border-[#8B5CF6] focus:ring-[#8B5CF6]/25"
            }`}
          />
        ))}
      </div>

      {error ? (
        <p role="alert" className="text-xs font-medium text-rose-400">
          {error}
        </p>
      ) : null}
    </div>
  );
}