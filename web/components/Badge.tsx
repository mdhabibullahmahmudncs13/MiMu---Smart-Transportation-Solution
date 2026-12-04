import React from "react";
import { cn } from "@/lib/utils";

interface BadgeProps {
  children: React.ReactNode;
  variant?:
    | "success"
    | "warning"
    | "error"
    | "info"
    | "neutral"
    | "favorite"
    | "new"
    | "rausch";
  className?: string;
}

export function Badge({
  children,
  variant = "neutral",
  className,
}: BadgeProps) {
  const variants = {
    success:
      "bg-surface-soft text-ink border border-hairline px-3 py-1 text-xs font-semibold",
    warning:
      "bg-surface-strong text-body border border-hairline px-3 py-1 text-xs font-semibold",
    error:
      "bg-red-50 text-error border border-error/20 px-3 py-1 text-xs font-semibold",
    info:
      "bg-primary/10 text-primary-active border border-primary/20 px-3 py-1 text-xs font-semibold",
    rausch:
      "bg-primary text-on-primary px-3 py-1 text-xs font-semibold",
    neutral:
      "bg-surface-soft text-muted border border-hairline px-3 py-1 text-xs font-medium",
    favorite:
      "bg-canvas text-ink shadow-card-float px-3 py-1 text-[11px] font-semibold leading-[1.18]",
    new:
      "bg-ink text-on-primary px-1.5 py-0.5 text-[8px] font-bold leading-[1.25] tracking-[0.32px] uppercase",
  };

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full",
        variants[variant],
        className
      )}
    >
      {children}
    </span>
  );
}
