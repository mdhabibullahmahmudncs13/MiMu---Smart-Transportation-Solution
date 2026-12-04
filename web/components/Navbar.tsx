"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import {
  Car,
  Truck,
  ShieldCheck,
  Globe,
  Menu,
  User as UserIcon,
  LogOut,
} from "lucide-react";
import { api, User } from "@/lib/api";
import { Badge } from "./Badge";

export function Navbar() {
  const [user, setUser] = useState<User | null>(null);
  const router = useRouter();
  const pathname = usePathname();
  const mobileMenuRef = useRef<HTMLUListElement>(null);

  useEffect(() => {
    if (!api.getToken()) {
      setUser(null);
      return;
    }
    api
      .getMe()
      .then(setUser)
      .catch(() => setUser(null));
  }, [pathname]);

  useEffect(() => {
    // Close mobile popover menu on navigation
    const el = mobileMenuRef.current as
      | (HTMLUListElement & { hidePopover?: () => void })
      | null;
    try {
      if (el && el.matches(":popover-open")) {
        el.hidePopover?.();
      }
    } catch {
      // ignore on browsers without :popover-open selector
    }
  }, [pathname]);

  const handleLogout = () => {
    api.logout();
    setUser(null);
    router.push("/login");
  };

  const navItems = [
    {
      href: "/",
      label: "Rides",
      icon: Car,
      isNew: false,
      active: pathname === "/",
    },
    {
      href: "/business",
      label: "Rentals",
      icon: Truck,
      isNew: true,
      active: pathname.startsWith("/business"),
    },
    {
      href: "/admin",
      label: "Operations",
      icon: ShieldCheck,
      isNew: true,
      active: pathname.startsWith("/admin"),
    },
  ];

  return (
    <header className="sticky top-0 z-40 bg-canvas border-b border-hairline">
      <div className="max-w-[1280px] mx-auto min-h-[80px] px-4 tablet:px-6 desktop:px-10 flex items-center justify-between gap-4">
        {/* Left: Brand Wordmark */}
        <Link
          href="/"
          className="inline-flex items-center gap-2.5 shrink-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-ink rounded-sm"
        >
          <span
            aria-hidden="true"
            className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-on-primary font-bold text-base tracking-tight"
          >
            M
          </span>
          <span className="font-bold text-xl tracking-tight text-primary">
            mimu
          </span>
        </Link>

        {/* Center: Three-product top nav (hidden on mobile <744px, shown inline >=744px) */}
        <nav aria-label="Primary" className="flex items-center">
          <ul className="hidden tablet:flex items-center gap-8">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    aria-current={item.active ? "page" : undefined}
                    className={`mimu-tab-indicator inline-flex items-center gap-2.5 py-3 text-base font-semibold transition-colors whitespace-nowrap focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-ink rounded-sm ${
                      item.active
                        ? "text-ink"
                        : "text-muted hover:text-ink"
                    }`}
                  >
                    <span className="relative inline-flex items-center justify-center">
                      <Icon
                        aria-hidden="true"
                        className="w-6 h-6"
                        strokeWidth={1.75}
                      />
                      {item.isNew && (
                        <Badge
                          variant="new"
                          className="absolute -top-2 -right-5 pointer-events-none"
                        >
                          NEW
                        </Badge>
                      )}
                    </span>
                    <span>{item.label}</span>
                  </Link>
                </li>
              );
            })}
          </ul>

          {/* Mobile collapsed menu trigger using native Popover API */}
          <div className="tablet:hidden relative">
            <button
              type="button"
              className="inline-flex items-center gap-2 min-h-[44px] px-3.5 py-2 rounded-full border border-hairline bg-canvas text-ink text-sm font-medium hover:shadow-card-float transition-shadow focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
              aria-controls="mobile-site-menu"
              {...({
                popovertarget: "mobile-site-menu",
                popovertargetaction: "toggle",
              } as any)}
            >
              <Menu aria-hidden="true" className="w-4 h-4" />
              <span>Menu</span>
            </button>

            <ul
              ref={mobileMenuRef}
              id="mobile-site-menu"
              {...({ popover: "auto" } as any)}
              className="fixed inset-auto top-[76px] right-4 w-[min(85dvw,18rem)] max-h-[calc(100dvh-6rem)] overflow-auto rounded-md bg-canvas border border-hairline shadow-card-float p-2 m-0"
            >
              {navItems.map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      aria-current={item.active ? "page" : undefined}
                      className={`flex items-center justify-between px-3.5 py-3 rounded-sm text-sm font-semibold transition-colors ${
                        item.active
                          ? "bg-surface-soft text-ink"
                          : "text-muted hover:bg-surface-soft hover:text-ink"
                      }`}
                    >
                      <span className="inline-flex items-center gap-3">
                        <Icon aria-hidden="true" className="w-5 h-5" />
                        <span>{item.label}</span>
                      </span>
                      {item.isNew && <Badge variant="new">NEW</Badge>}
                    </Link>
                  </li>
                );
              })}
              <li className="border-t border-hairline-soft my-1.5" />
              {user ? (
                <>
                  <li className="px-3.5 py-2 text-xs text-muted">
                    Signed in as{" "}
                    <span className="font-semibold text-ink">{user.name}</span>{" "}
                    ({user.role})
                  </li>
                  <li>
                    <button
                      type="button"
                      onClick={handleLogout}
                      className="w-full text-left flex items-center gap-2.5 px-3.5 py-2.5 rounded-sm text-sm font-medium text-error hover:bg-surface-soft"
                    >
                      <LogOut aria-hidden="true" className="w-4 h-4" />
                      <span>Log out</span>
                    </button>
                  </li>
                </>
              ) : (
                <>
                  <li>
                    <Link
                      href="/login"
                      className="block px-3.5 py-2.5 rounded-sm text-sm font-semibold text-ink hover:bg-surface-soft"
                    >
                      Sign in
                    </Link>
                  </li>
                  <li>
                    <Link
                      href="/register"
                      className="block px-3.5 py-2.5 rounded-sm text-sm font-semibold text-primary hover:bg-surface-soft"
                    >
                      Create account
                    </Link>
                  </li>
                </>
              )}
            </ul>
          </div>
        </nav>

        {/* Right: Host / Fleet utility + Account menu */}
        <div className="hidden tablet:flex items-center gap-2 shrink-0">
          <Link
            href="/business/jobs/new"
            className="px-3.5 py-2.5 rounded-full text-sm font-medium text-ink hover:bg-surface-soft transition-colors whitespace-nowrap focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
          >
            Post a fleet job
          </Link>

          <Link
            href="/business"
            aria-label="Language and currency settings"
            className="w-10 h-10 rounded-full bg-surface-strong hover:bg-hairline-soft flex items-center justify-center text-ink transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
          >
            <Globe aria-hidden="true" className="w-4 h-4" />
          </Link>

          {user ? (
            <div className="flex items-center gap-2 pl-2 pr-1.5 py-1.5 rounded-full border border-hairline bg-canvas hover:shadow-card-float transition-shadow">
              <span className="text-sm font-medium text-ink pl-1.5 max-w-[140px] truncate">
                {user.name}
              </span>
              <span className="text-[11px] font-semibold uppercase tracking-wide bg-surface-soft text-muted px-2 py-0.5 rounded-full">
                {user.role}
              </span>
              <button
                type="button"
                onClick={handleLogout}
                aria-label="Log out"
                title="Log out"
                className="w-8 h-8 rounded-full bg-surface-strong hover:bg-hairline text-ink flex items-center justify-center transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
              >
                <LogOut aria-hidden="true" className="w-3.5 h-3.5" />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <Link
                href="/login"
                className="inline-flex items-center gap-2 min-h-[42px] px-4 py-2 rounded-full border border-hairline bg-canvas text-sm font-medium text-ink hover:shadow-card-float transition-shadow whitespace-nowrap focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
              >
                <UserIcon aria-hidden="true" className="w-4 h-4 text-muted" />
                <span>Sign in</span>
              </Link>
              <Link
                href="/register"
                className="inline-flex items-center min-h-[42px] px-4 py-2 rounded-full bg-primary hover:bg-primary-active text-on-primary text-sm font-medium transition-colors whitespace-nowrap focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
              >
                Sign up
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
