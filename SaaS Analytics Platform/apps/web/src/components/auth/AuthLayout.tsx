"use client";

import * as React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Activity, BarChart3, ShieldCheck, Sparkles } from "lucide-react";

interface AuthLayoutProps {
  children: React.ReactNode;
  brandName?: string;
  tagline?: string;
}

export function AuthLayout({
  children,
  brandName = "PulseMetric",
  tagline = "Real-time product and revenue analytics built for high-velocity teams.",
}: AuthLayoutProps) {
  return (
    <div className="relative min-h-screen w-full overflow-x-hidden bg-[#0B1020] text-[#F8FAFC]">
      {/* Subtle ambient background gradients */}
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 overflow-hidden"
      >
        <div className="absolute -left-32 -top-32 h-[420px] w-[420px] rounded-full bg-[#8B5CF6]/15 blur-[120px]" />
        <div className="absolute right-0 top-1/3 h-[380px] w-[380px] rounded-full bg-[#6366F1]/15 blur-[130px]" />
        <div className="absolute bottom-0 left-1/3 h-[300px] w-[460px] rounded-full bg-[#8B5CF6]/10 blur-[120px]" />
      </div>

      <div className="relative z-10 grid min-h-screen w-full grid-cols-1 lg:grid-cols-2">
        {/* Left Branding & Visual Showcase (Desktop) */}
        <aside className="hidden flex-col justify-between border-r border-white/10 bg-[#0D1326]/70 p-10 backdrop-blur-xl lg:flex xl:p-14">
          <div className="flex items-center justify-between">
            <Link href="/login" className="group inline-flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-[#8B5CF6] to-[#6366F1] text-white shadow-lg shadow-[#8B5CF6]/25 transition-transform duration-200 group-hover:scale-105">
                <BarChart3 className="h-5 w-5" />
              </span>
              <span className="text-lg font-semibold tracking-tight text-[#F8FAFC]">
                {brandName}
              </span>
            </Link>
            {/* <span className="inline-flex items-center gap-1.5 rounded-full border border-[#8B5CF6]/30 bg-[#8B5CF6]/10 px-3 py-1 text-xs font-medium text-[#C4B5FD]">
              <Sparkles className="h-3.5 w-3.5 text-[#8B5CF6]" />
              Analytics v2.4
            </span> */}
          </div>

          <motion.div
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, ease: "easeOut" }}
            className="my-auto max-w-lg space-y-6"
          >
            <h1 className="text-3xl font-semibold leading-tight tracking-tight text-[#F8FAFC] xl:text-4xl">
              {tagline}
            </h1>
            <p className="text-sm leading-relaxed text-[#94A3B8]">
              Track cohort retention, event streams, and MRR movement in one
              low-latency workspace with role-based access control.
            </p>

            {/* Glassmorphic telemetry preview card */}
            <div className="rounded-2xl border border-white/10 bg-[#131B2E]/80 p-5 shadow-2xl shadow-black/40 backdrop-blur-md">
              <div className="mb-4 flex items-center justify-between border-b border-white/10 pb-3">
                <div className="flex items-center gap-2 text-xs font-medium text-[#94A3B8]">
                  <Activity className="h-4 w-4 text-[#10B981]" />
                  <span>Event Stream Pipeline</span>
                </div>
                <span className="rounded-md bg-[#10B981]/15 px-2 py-0.5 text-[11px] font-medium text-[#10B981]">
                  99.98% Uptime
                </span>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div className="rounded-xl border border-white/5 bg-[#0B1020]/70 p-3">
                  <p className="text-[11px] text-[#94A3B8]">Net Retention</p>
                  <p className="mt-1 text-lg font-semibold text-[#F8FAFC]">124.8%</p>
                </div>
                <div className="rounded-xl border border-white/5 bg-[#0B1020]/70 p-3">
                  <p className="text-[11px] text-[#94A3B8]">P95 Query</p>
                  <p className="mt-1 text-lg font-semibold text-[#F8FAFC]">42ms</p>
                </div>
                <div className="rounded-xl border border-white/5 bg-[#0B1020]/70 p-3">
                  <p className="text-[11px] text-[#94A3B8]">Active Events</p>
                  <p className="mt-1 text-lg font-semibold text-[#8B5CF6]">18.4M</p>
                </div>
              </div>
            </div>
          </motion.div>

          <div className="flex items-center gap-2 text-xs text-[#94A3B8]">
            <ShieldCheck className="h-4 w-4 text-[#8B5CF6]" />
            <span>SOC2 Type II ready • Encrypted sessions • SSO & 2FA support</span>
          </div>
        </aside>

        {/* Right Form Column (Full width on mobile) */}
        <main className="flex min-h-screen flex-col items-center justify-center px-4 py-10 sm:px-6 lg:px-10">
          {/* Mobile Brand Header */}
          <div className="mb-6 flex w-full max-w-md items-center justify-between lg:hidden">
            <Link href="/login" className="inline-flex items-center gap-2.5">
              <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#8B5CF6] to-[#6366F1] text-white shadow-md shadow-[#8B5CF6]/25">
                <BarChart3 className="h-4 w-4" />
              </span>
              <span className="text-base font-semibold tracking-tight text-[#F8FAFC]">
                {brandName}
              </span>
            </Link>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, ease: "easeOut" }}
            className="w-full max-w-md"
          >
            {children}
          </motion.div>
        </main>
      </div>
    </div>
  );
}