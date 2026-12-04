"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Calendar,
  MapPin,
  ShieldCheck,
  Truck,
  FileText,
  AlertCircle,
} from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Button } from "@/components/Button";
import { Badge } from "@/components/Badge";
import { ModalDialog } from "@/components/ModalDialog";
import { api, RentalJob, Quote } from "@/lib/api";

export default function JobDetailPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = Number(params?.id);

  const [job, setJob] = useState<RentalJob | null>(null);
  const [quotes, setQuotes] = useState<Quote[]>([]);
  const [loading, setLoading] = useState(true);
  const [acceptingId, setAcceptingId] = useState<number | null>(null);
  const [pendingQuote, setPendingQuote] = useState<Quote | null>(null);
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    if (!jobId) return;
    loadDetails();
  }, [jobId]);

  const loadDetails = async () => {
    setLoading(true);
    try {
      const [fetchedJob, fetchedQuotes] = await Promise.all([
        api.getJob(jobId),
        api.getJobQuotes(jobId),
      ]);
      setJob(fetchedJob);
      setQuotes(fetchedQuotes);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const confirmAcceptQuote = async () => {
    if (!pendingQuote) return;
    const quote = pendingQuote;
    setPendingQuote(null);
    setActionError("");
    setAcceptingId(quote.id);

    try {
      const booking = await api.acceptQuote(quote.id);
      router.push(`/business/checkout/${booking.id}?amount=${quote.price * 0.3}`);
    } catch (err: any) {
      setActionError(err.message || "Failed to accept quote");
    } finally {
      setAcceptingId(null);
    }
  };

  const lowestQuote = quotes.length
    ? quotes.reduce((min, q) => (q.price < min.price ? q : min), quotes[0])
    : null;

  return (
    <div className="flex-1 flex flex-col bg-canvas">
      <Navbar />

      <main
        id="main-content"
        className="max-w-[1080px] w-full mx-auto px-4 tablet:px-6 py-8 tablet:py-12 flex-1"
      >
        <div className="mb-6">
          <Link
            href="/business"
            className="inline-flex items-center gap-2 text-sm font-medium text-ink hover:underline"
          >
            <ArrowLeft aria-hidden="true" className="w-4 h-4" />
            <span>Back to business portal</span>
          </Link>
        </div>

        {loading ? (
          <div className="py-20 text-center text-muted text-sm">
            Loading job details...
          </div>
        ) : !job ? (
          <div className="py-20 text-center text-muted text-sm">
            Job not found.
          </div>
        ) : (
          <div className="grid grid-cols-1 desktop:grid-cols-[1.8fr_1fr] gap-10 items-start">
            {/* Left Column: Listing-detail style specs + quotes */}
            <div className="space-y-8 min-w-0">
              <div className="border-b border-hairline-soft pb-6">
                <div className="flex flex-wrap items-center gap-3 mb-2">
                  <Badge
                    variant={
                      job.status === "open"
                        ? "info"
                        : job.status === "confirmed"
                        ? "success"
                        : "warning"
                    }
                  >
                    {job.status}
                  </Badge>
                  <span className="text-sm text-muted">Job #{job.id}</span>
                </div>
                <h1 className="text-[1.375rem] font-medium leading-[1.18] tracking-[-0.44px] text-ink">
                  {job.route_or_site}
                </h1>
              </div>

              {actionError && (
                <div
                  role="alert"
                  className="p-3.5 bg-red-50 text-error text-sm rounded-sm border border-error/25 flex items-start gap-2.5"
                >
                  <AlertCircle
                    aria-hidden="true"
                    className="w-4 h-4 mt-0.5 shrink-0"
                  />
                  <span>{actionError}</span>
                </div>
              )}

              {/* Amenity-row specs */}
              <section aria-labelledby="specs-heading">
                <h2
                  id="specs-heading"
                  className="text-[1.3125rem] font-bold leading-[1.43] text-ink mb-3"
                >
                  What this dispatch requires
                </h2>
                <div className="border-y border-hairline-soft divide-y divide-hairline-soft">
                  <div className="py-3 flex items-center gap-4 text-base text-ink">
                    <Truck
                      aria-hidden="true"
                      className="w-5 h-5 text-ink shrink-0"
                    />
                    <span>
                      Vehicle category:{" "}
                      <strong className="font-semibold uppercase">
                        {job.vehicle_type}
                      </strong>
                    </span>
                  </div>
                  <div className="py-3 flex items-center gap-4 text-base text-ink">
                    <MapPin
                      aria-hidden="true"
                      className="w-5 h-5 text-ink shrink-0"
                    />
                    <span>Route / Site: {job.route_or_site}</span>
                  </div>
                  <div className="py-3 flex items-center gap-4 text-base text-ink">
                    <Calendar
                      aria-hidden="true"
                      className="w-5 h-5 text-ink shrink-0"
                    />
                    <span>Scheduled start date: {job.start_date}</span>
                  </div>
                  {job.details && (
                    <div className="py-3 flex items-start gap-4 text-base text-body">
                      <FileText
                        aria-hidden="true"
                        className="w-5 h-5 text-ink mt-0.5 shrink-0"
                      />
                      <span>{job.details}</span>
                    </div>
                  )}
                </div>
              </section>

              {/* Rating-display-card style Quote Summary */}
              <section
                aria-label="Fleet quotes summary"
                className="py-6 border-b border-hairline-soft text-center"
              >
                <div className="inline-flex items-center gap-4">
                  <svg
                    aria-hidden="true"
                    viewBox="0 0 24 44"
                    className="w-6 h-11 text-ink"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="1.75"
                  >
                    <path d="M18 6C10 10 6 18 6 26c0 6 4 11 10 14" />
                    <path d="M12 12l-4-2M10 19l-5-1M10 27l-5 1M13 34l-4 3" />
                  </svg>
                  <span className="text-[4rem] font-bold leading-[1.1] tracking-[-1px] text-ink">
                    {quotes.length}
                  </span>
                  <svg
                    aria-hidden="true"
                    viewBox="0 0 24 44"
                    className="w-6 h-11 text-ink"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="1.75"
                  >
                    <path d="M6 6c8 4 12 12 12 20 0 6-4 11-10 14" />
                    <path d="M12 12l4-2M14 19l5-1M14 27l5 1M11 34l4 3" />
                  </svg>
                </div>
                <p className="text-base font-semibold text-ink mt-2">
                  {quotes.length === 1
                    ? "Verified fleet quote"
                    : "Verified fleet quotes"}
                </p>
                <p className="text-sm text-muted mt-0.5">
                  All operators pass document review and 30% escrow hold before
                  dispatch
                </p>
              </section>

              {/* Quotes List (Host-card styling) */}
              <section aria-labelledby="quotes-heading">
                <h2
                  id="quotes-heading"
                  className="text-[1.25rem] font-semibold leading-[1.2] tracking-[-0.18px] text-ink mb-4"
                >
                  Received fleet quotes ({quotes.length})
                </h2>

                {quotes.length === 0 ? (
                  <div className="bg-surface-soft border border-hairline rounded-md p-8 text-center">
                    <p className="text-base font-semibold text-ink">
                      No quotes received yet
                    </p>
                    <p className="text-sm text-muted mt-1">
                      Verified vehicle owners are reviewing your job
                      specification.
                    </p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {quotes.map((quote) => (
                      <div
                        key={quote.id}
                        className="bg-canvas border border-hairline rounded-md p-6 hover:shadow-card-float transition-shadow flex flex-col tablet:flex-row items-start tablet:items-center justify-between gap-4"
                      >
                        <div className="space-y-1.5">
                          <div className="flex flex-wrap items-center gap-2.5">
                            <span className="font-semibold text-base text-ink">
                              {quote.owner_name || `Owner #${quote.owner_id}`}
                            </span>
                            {quote.vehicle_plate && (
                              <span className="text-xs bg-surface-soft px-2.5 py-0.5 rounded-full text-muted border border-hairline font-mono font-medium">
                                {quote.vehicle_plate}
                              </span>
                            )}
                            <Badge
                              variant={
                                quote.status === "accepted"
                                  ? "success"
                                  : quote.status === "declined"
                                  ? "error"
                                  : "warning"
                              }
                            >
                              {quote.status}
                            </Badge>
                          </div>
                          <p className="text-xs text-muted">
                            Submitted on{" "}
                            {new Date(quote.created_at).toLocaleDateString()}
                          </p>
                        </div>

                        <div className="flex items-center gap-5 w-full tablet:w-auto justify-between tablet:justify-end">
                          <div className="text-left tablet:text-right">
                            <span className="text-xs text-muted block">
                              Total quote
                            </span>
                            <span className="text-[1.3125rem] font-bold text-ink">
                              ৳{quote.price.toFixed(2)}
                            </span>
                          </div>

                          {(job.status === "open" || job.status === "quoted") && (
                            <Button
                              variant="primary"
                              size="sm"
                              disabled={acceptingId === quote.id}
                              onClick={() => setPendingQuote(quote)}
                            >
                              {acceptingId === quote.id
                                ? "Accepting..."
                                : "Accept quote"}
                            </Button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </section>
            </div>

            {/* Right Column: Sticky Reservation Card */}
            <aside className="desktop:sticky desktop:top-28 bg-canvas rounded-md border border-hairline shadow-card-float p-6 space-y-5">
              <div>
                <span className="text-xs text-muted block">
                  {lowestQuote ? "Lowest quote available" : "Awaiting bids"}
                </span>
                <div className="text-[1.3125rem] font-bold text-ink mt-0.5">
                  {lowestQuote ? `৳${lowestQuote.price.toFixed(2)}` : "Open"}
                </div>
              </div>

              <div className="rounded-sm border border-hairline divide-y divide-hairline text-sm">
                <div className="p-3 flex justify-between gap-2">
                  <span className="text-muted">Vehicle</span>
                  <span className="font-semibold text-ink uppercase">
                    {job.vehicle_type}
                  </span>
                </div>
                <div className="p-3 flex justify-between gap-2">
                  <span className="text-muted">Start date</span>
                  <span className="font-semibold text-ink">
                    {job.start_date}
                  </span>
                </div>
              </div>

              {lowestQuote &&
              (job.status === "open" || job.status === "quoted") ? (
                <>
                  <Button
                    variant="primary"
                    className="w-full"
                    disabled={acceptingId === lowestQuote.id}
                    onClick={() => setPendingQuote(lowestQuote)}
                  >
                    {acceptingId === lowestQuote.id
                      ? "Accepting..."
                      : "Reserve lowest quote"}
                  </Button>

                  <div className="space-y-2 pt-2 border-t border-hairline-soft text-sm">
                    <div className="flex justify-between text-body">
                      <span>30% advance escrow hold</span>
                      <span>৳{(lowestQuote.price * 0.3).toFixed(2)}</span>
                    </div>
                    <div className="flex justify-between text-body">
                      <span>70% upon delivery proof</span>
                      <span>৳{(lowestQuote.price * 0.7).toFixed(2)}</span>
                    </div>
                    <div className="flex justify-between font-semibold text-ink pt-2 border-t border-hairline-soft">
                      <span>Total contract</span>
                      <span>৳{lowestQuote.price.toFixed(2)}</span>
                    </div>
                  </div>
                </>
              ) : (
                <div className="text-sm text-muted flex items-start gap-2.5 bg-surface-soft p-3.5 rounded-sm">
                  <ShieldCheck
                    aria-hidden="true"
                    className="w-4 h-4 text-ink mt-0.5 shrink-0"
                  />
                  <span>
                    Escrow holds 30% upfront and releases the balance only after
                    you confirm delivery proof.
                  </span>
                </div>
              )}
            </aside>
          </div>
        )}
      </main>

      <ModalDialog
        open={pendingQuote !== null}
        title="Confirm quote acceptance"
        onClose={() => setPendingQuote(null)}
      >
        {pendingQuote && (
          <div className="space-y-5">
            <p className="text-sm text-body">
              Accept quote from{" "}
              <strong className="font-semibold text-ink">
                {pendingQuote.owner_name || `Owner #${pendingQuote.owner_id}`}
              </strong>{" "}
              for{" "}
              <strong className="font-semibold text-ink">
                ৳{pendingQuote.price.toFixed(2)}
              </strong>
              ? You will proceed to the 30% escrow advance hold (৳
              {(pendingQuote.price * 0.3).toFixed(2)}).
            </p>
            <div className="flex flex-col-reverse tablet:flex-row justify-end gap-3">
              <Button
                variant="secondary"
                size="sm"
                autoFocus
                onClick={() => setPendingQuote(null)}
              >
                Cancel
              </Button>
              <Button
                variant="primary"
                size="sm"
                onClick={confirmAcceptQuote}
              >
                Accept &amp; continue
              </Button>
            </div>
          </div>
        )}
      </ModalDialog>

      <Footer />
    </div>
  );
}
