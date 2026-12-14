import * as React from "react";

interface AuthCardProps {
  title: string;
  subtitle: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
}

export function AuthCard({ title, subtitle, children, footer }: AuthCardProps) {
  return (
    <div className="rounded-2xl border border-white/10 bg-[#131B2E]/90 p-6 shadow-2xl shadow-black/50 backdrop-blur-xl sm:p-8">
      <div className="mb-6 space-y-1.5">
        <h2 className="text-2xl font-semibold tracking-tight text-[#F8FAFC]">
          {title}
        </h2>
        <p className="text-sm leading-relaxed text-[#94A3B8]">{subtitle}</p>
      </div>

      <div>{children}</div>

      {footer ? (
        <div className="mt-6 border-t border-white/10 pt-5">{footer}</div>
      ) : null}
    </div>
  );
}