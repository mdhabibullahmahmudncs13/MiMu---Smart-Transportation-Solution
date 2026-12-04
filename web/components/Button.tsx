import React from "react";
import { cn } from "@/lib/utils";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "tertiary" | "pill" | "danger" | "ghost";
  size?: "sm" | "md" | "lg";
}

export function Button({
  className,
  variant = "primary",
  size = "md",
  type = "button",
  ...props
}: ButtonProps) {
  const baseStyles =
    "inline-flex items-center justify-center gap-2 font-medium transition-colors duration-150 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink disabled:cursor-not-allowed";

  const variants = {
    primary:
      "rounded-sm bg-primary text-on-primary hover:bg-primary-active active:bg-primary-active disabled:bg-primary-disabled disabled:text-on-primary",
    secondary:
      "rounded-sm bg-canvas text-ink border border-ink hover:bg-surface-soft active:bg-surface-strong disabled:border-border-strong disabled:text-muted-soft",
    tertiary:
      "rounded-sm bg-transparent text-ink hover:underline disabled:text-muted-soft",
    ghost:
      "rounded-sm bg-transparent text-ink hover:bg-surface-soft disabled:text-muted-soft",
    pill:
      "rounded-full bg-primary text-on-primary hover:bg-primary-active active:bg-primary-active disabled:bg-primary-disabled disabled:text-on-primary",
    danger:
      "rounded-sm bg-error text-on-primary hover:bg-error-hover active:bg-error-hover disabled:opacity-50",
  };

  const sizes = {
    sm:
      variant === "pill"
        ? "min-h-[40px] px-5 py-2.5 text-sm leading-[1.29]"
        : "min-h-[40px] px-4 py-2 text-sm leading-[1.29]",
    md: "min-h-[48px] px-6 py-3.5 text-base leading-[1.25]",
    lg: "min-h-[52px] px-7 py-3.5 text-base leading-[1.25]",
  };

  return (
    <button
      type={type}
      className={cn(baseStyles, variants[variant], sizes[size], className)}
      {...props}
    />
  );
}
