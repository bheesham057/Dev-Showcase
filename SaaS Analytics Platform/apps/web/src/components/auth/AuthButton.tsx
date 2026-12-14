import * as React from "react";
import { Loader2 } from "lucide-react";

interface AuthButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  loading?: boolean;
  loadingText?: string;
  variant?: "primary" | "secondary";
}

export function AuthButton({
  children,
  loading = false,
  loadingText = "Processing...",
  variant = "primary",
  disabled,
  className = "",
  ...props
}: AuthButtonProps) {
  const isDisabled = disabled || loading;

  const variantClasses =
    variant === "primary"
      ? "bg-gradient-to-r from-[#8B5CF6] to-[#6366F1] text-white shadow-lg shadow-[#8B5CF6]/25 hover:brightness-110 focus:ring-[#8B5CF6]/40"
      : "border border-white/15 bg-white/5 text-[#F8FAFC] hover:bg-white/10 focus:ring-[#6366F1]/40";

  return (
    <button
      type="submit"
      disabled={isDisabled}
      aria-busy={loading}
      className={`inline-flex h-11 w-full items-center justify-center gap-2 rounded-xl px-4 text-sm font-semibold transition-all duration-150 focus:outline-none focus:ring-2 disabled:cursor-not-allowed disabled:opacity-50 ${variantClasses} ${className}`}
      {...props}
    >
      {loading ? (
        <>
          <Loader2 className="h-4 w-4 animate-spin" />
          <span>{loadingText}</span>
        </>
      ) : (
        children
      )}
    </button>
  );
}