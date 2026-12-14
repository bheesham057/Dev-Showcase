import * as React from "react";
import { Check, X } from "lucide-react";

interface PasswordStrengthProps {
  password: string;
}

interface Requirement {
  label: string;
  met: boolean;
}

export function PasswordStrength({ password }: PasswordStrengthProps) {
  const requirements: Requirement[] = [
    { label: "8+ characters", met: password.length >= 8 },
    { label: "Uppercase letter", met: /[A-Z]/.test(password) },
    { label: "Lowercase letter", met: /[a-z]/.test(password) },
    { label: "Number", met: /[0-9]/.test(password) },
    { label: "Special character", met: /[^A-Za-z0-9]/.test(password) },
  ];

  const score = requirements.filter((r) => r.met).length;

  const strengthMeta = React.useMemo(() => {
    if (!password) {
      return { label: "Enter a password", barColor: "bg-white/10", textColor: "text-[#94A3B8]", width: "0%" };
    }
    if (score <= 2) {
      return { label: "Weak", barColor: "bg-rose-500", textColor: "text-rose-400", width: "33%" };
    }
    if (score <= 3) {
      return { label: "Fair", barColor: "bg-amber-400", textColor: "text-amber-300", width: "66%" };
    }
    return { label: "Strong", barColor: "bg-[#10B981]", textColor: "text-[#10B981]", width: "100%" };
  }, [password, score]);

  return (
    <div className="space-y-2.5 rounded-xl border border-white/10 bg-[#0B1020]/60 p-3.5">
      <div className="flex items-center justify-between text-xs">
        <span className="text-[#94A3B8]">Password strength</span>
        <span className={`font-medium ${strengthMeta.textColor}`}>
          {strengthMeta.label}
        </span>
      </div>

      <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
        <div
          className={`h-full rounded-full transition-all duration-200 ${strengthMeta.barColor}`}
          style={{ width: strengthMeta.width }}
        />
      </div>

      <ul className="grid grid-cols-1 gap-1.5 pt-1 sm:grid-cols-2">
        {requirements.map((req) => (
          <li
            key={req.label}
            className={`flex items-center gap-1.5 text-xs ${
              req.met ? "text-[#10B981]" : "text-[#94A3B8]"
            }`}
          >
            {req.met ? (
              <Check className="h-3.5 w-3.5 shrink-0" />
            ) : (
              <X className="h-3.5 w-3.5 shrink-0 opacity-60" />
            )}
            <span>{req.label}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}