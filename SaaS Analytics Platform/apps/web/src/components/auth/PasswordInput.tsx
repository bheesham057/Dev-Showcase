"use client";

import * as React from "react";
import { Eye, EyeOff, Lock } from "lucide-react";

interface PasswordInputProps
  extends Omit<React.InputHTMLAttributes<HTMLInputElement>, "type"> {
  label: string;
  error?: string;
}

export const PasswordInput = React.forwardRef<
  HTMLInputElement,
  PasswordInputProps
>(({ id, label, error, className = "", ...props }, ref) => {
  const [visible, setVisible] = React.useState(false);
  const inputId = id ?? React.useId();

  return (
    <div className="space-y-1.5">
      <label
        htmlFor={inputId}
        className="block text-sm font-medium text-[#F8FAFC]"
      >
        {label}
      </label>

      <div className="relative flex items-center">
        <span className="pointer-events-none absolute left-3.5 text-[#94A3B8]">
          <Lock className="h-4 w-4" />
        </span>

        <input
          ref={ref}
          id={inputId}
          type={visible ? "text" : "password"}
          aria-invalid={Boolean(error)}
          aria-describedby={error ? `${inputId}-error` : undefined}
          className={`h-11 w-full rounded-xl border bg-[#0B1020]/80 pl-10 pr-11 text-sm text-[#F8FAFC] placeholder-[#94A3B8]/60 transition-colors duration-150 focus:outline-none focus:ring-2 disabled:cursor-not-allowed disabled:opacity-50 ${
            error
              ? "border-rose-500/80 focus:border-rose-500 focus:ring-rose-500/20"
              : "border-white/10 hover:border-white/20 focus:border-[#8B5CF6] focus:ring-[#8B5CF6]/25"
          } ${className}`}
          {...props}
        />

        <button
          type="button"
          onClick={() => setVisible((prev) => !prev)}
          aria-label={visible ? "Hide password" : "Show password"}
          className="absolute right-2.5 flex h-8 w-8 items-center justify-center rounded-lg text-[#94A3B8] transition-colors hover:bg-white/5 hover:text-[#F8FAFC] focus:outline-none focus:ring-2 focus:ring-[#8B5CF6]/40"
        >
          {visible ? (
            <EyeOff className="h-4 w-4" />
          ) : (
            <Eye className="h-4 w-4" />
          )}
        </button>
      </div>

      {error ? (
        <p
          id={`${inputId}-error`}
          role="alert"
          className="text-xs font-medium text-rose-400"
        >
          {error}
        </p>
      ) : null}
    </div>
  );
});

PasswordInput.displayName = "PasswordInput";