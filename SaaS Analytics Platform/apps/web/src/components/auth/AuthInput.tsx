import * as React from "react";

interface AuthInputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
  leadingIcon?: React.ReactNode;
}

export const AuthInput = React.forwardRef<HTMLInputElement, AuthInputProps>(
  ({ id, label, error, leadingIcon, className = "", ...props }, ref) => {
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
          {leadingIcon ? (
            <span className="pointer-events-none absolute left-3.5 text-[#94A3B8]">
              {leadingIcon}
            </span>
          ) : null}

          <input
            ref={ref}
            id={inputId}
            aria-invalid={Boolean(error)}
            aria-describedby={error ? `${inputId}-error` : undefined}
            className={`h-11 w-full rounded-xl border bg-[#0B1020]/80 text-sm text-[#F8FAFC] placeholder-[#94A3B8]/60 transition-colors duration-150 focus:outline-none focus:ring-2 disabled:cursor-not-allowed disabled:opacity-50 ${
              leadingIcon ? "pl-10" : "pl-3.5"
            } pr-3.5 ${
              error
                ? "border-rose-500/80 focus:border-rose-500 focus:ring-rose-500/20"
                : "border-white/10 hover:border-white/20 focus:border-[#8B5CF6] focus:ring-[#8B5CF6]/25"
            } ${className}`}
            {...props}
          />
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
  }
);

AuthInput.displayName = "AuthInput";