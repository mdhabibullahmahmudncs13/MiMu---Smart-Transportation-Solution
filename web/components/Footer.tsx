import Link from "next/link";
import { Globe } from "lucide-react";

export function Footer() {
  return (
    <footer className="bg-canvas border-t border-hairline-soft mt-auto">
      <div className="max-w-[1280px] mx-auto px-6 desktop:px-10 py-12">
        {/* 3-column footer link grid */}
        <div className="grid grid-cols-1 tablet:grid-cols-3 gap-8 tablet:gap-6">
          <div>
            <h2 className="text-base font-medium text-ink mb-4">Support</h2>
            <ul className="space-y-3 text-sm text-ink">
              <li>
                <Link href="/business" className="hover:underline">
                  Help Center
                </Link>
              </li>
              <li>
                <Link href="/admin" className="hover:underline">
                  Safety &amp; Verification
                </Link>
              </li>
              <li>
                <Link href="/business/jobs/new" className="hover:underline">
                  Cancellation &amp; Escrow Policy
                </Link>
              </li>
              <li>
                <Link href="/login" className="hover:underline">
                  Report a Trip Issue
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h2 className="text-base font-medium text-ink mb-4">
              Fleet &amp; Hosting
            </h2>
            <ul className="space-y-3 text-sm text-ink">
              <li>
                <Link href="/register" className="hover:underline">
                  List your vehicle fleet
                </Link>
              </li>
              <li>
                <Link href="/business/jobs/new" className="hover:underline">
                  Post a heavy rental job
                </Link>
              </li>
              <li>
                <Link href="/business" className="hover:underline">
                  Compare operator quotes
                </Link>
              </li>
              <li>
                <Link href="/admin" className="hover:underline">
                  Driver onboarding standards
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h2 className="text-base font-medium text-ink mb-4">MiMu</h2>
            <ul className="space-y-3 text-sm text-ink">
              <li>
                <Link href="/" className="hover:underline">
                  Everyday Commute Rides
                </Link>
              </li>
              <li>
                <Link href="/business" className="hover:underline">
                  Commercial Logistics
                </Link>
              </li>
              <li>
                <Link href="/admin" className="hover:underline">
                  Operations Oversight
                </Link>
              </li>
              <li>
                <Link href="/register" className="hover:underline">
                  Create an account
                </Link>
              </li>
            </ul>
          </div>
        </div>

        {/* Legal Band */}
        <div className="mt-10 pt-6 border-t border-hairline-soft flex flex-col tablet:flex-row items-start tablet:items-center justify-between gap-4 text-[13px] leading-[1.23] text-muted">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
            <span>© 2026 MiMu, Inc.</span>
            <span aria-hidden="true">·</span>
            <Link href="/" className="text-legal-link hover:underline">
              Privacy
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/" className="text-legal-link hover:underline">
              Terms
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/business" className="hover:underline">
              Sitemap
            </Link>
          </div>

          <div className="flex items-center gap-5 font-medium text-ink">
            <span className="inline-flex items-center gap-1.5">
              <Globe aria-hidden="true" className="w-4 h-4" />
              <span>English (US)</span>
            </span>
            <span>৳ BDT</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
