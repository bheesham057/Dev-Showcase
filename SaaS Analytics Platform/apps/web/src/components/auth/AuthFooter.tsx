import * as React from "react";
import Link from "next/link";

interface AuthFooterProps {
  promptText: string;
  linkLabel: string;
  linkHref: string;
}

export function AuthFooter({
  promptText,
  linkLabel,
  linkHref,
}: AuthFooterProps) {
  return (
    <p className="text-center text-sm text-[#94A3B8]">
      {promptText}{" "}
      <Link
        href={linkHref}
        className="font-medium text-[#8B5CF6] transition-colors hover:text-[#A78BFA] focus:outline-none focus:underline"
      >
        {linkLabel}
      </Link>
    </p>
  );
}