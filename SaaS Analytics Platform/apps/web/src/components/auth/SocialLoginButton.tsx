"use client";

import * as React from "react";
import { Loader2 } from "lucide-react";

interface SocialLoginButtonProps {
  /** Set true only when Google OAuth client ID and callback are configured */
  isConfigured?: boolean;
  onGoogleLogin?: () => Promise<void> | void;
  disabled?: boolean;
}

export function SocialLoginButton({
  isConfigured = false,
  onGoogleLogin,
  disabled = false,
}: SocialLoginButtonProps) {
  const [loading, setLoading] = React.useState(false);

  if (!isConfigured) {
    return null;
  }

  const handleClick = async () => {
    if (!onGoogleLogin || loading || disabled) return;
    setLoading(true);
    try {
      await onGoogleLogin();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="relative flex items-center py-1">
        <div className="flex-grow border-t border-white/10" />
        <span className="mx-3 shrink-0 text-xs font-medium uppercase tracking-wider text-[#94A3B8]">
          Or continue with
        </span>
        <div className="flex-grow border-t border-white/10" />
      </div>

      <button
        type="button"
        onClick={handleClick}
        disabled={disabled || loading}
        className="inline-flex h-11 w-full items-center justify-center gap-2.5 rounded-xl border border-white/15 bg-[#0B1020]/70 px-4 text-sm font-medium text-[#F8FAFC] transition-colors hover:border-white/25 hover:bg-white/5 focus:outline-none focus:ring-2 focus:ring-[#8B5CF6]/35 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {loading ? (
          <Loader2 className="h-4 w-4 animate-spin text-[#94A3B8]" />
        ) : (
          <svg className="h-4 w-4" viewBox="0 0 24 24" aria-hidden="true">
            <path
              fill="#4285F4"
              d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.54-1.14 2.85-2.4 3.72v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.73z"
            />
            <path
              fill="#34A853"
              d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.11-6.72-4.96H1.29v3.14C3.26 21.3 7.31 24 12 24z"
            />
            <path
              fill="#FBBC05"
              d="M5.28 14.24c-.24-.72-.38-1.49-.38-2.24s.14-1.52.38-2.24V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.99-3.14z"
            />
            <path
              fill="#EA4335"
              d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.99 3.14c.95-2.85 3.6-4.96 6.72-4.96z"
            />
          </svg>
        )}
        <span>Continue with Google</span>
      </button>
    </div>
  );
}