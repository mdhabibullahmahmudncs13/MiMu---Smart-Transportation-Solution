"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { CheckCircle2, Plus, Calendar, Truck } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Button } from "@/components/Button";
import { Badge } from "@/components/Badge";
import { api, RentalJob, Booking, User } from "@/lib/api";

export default function BusinessDashboard() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [jobs, setJobs] = useState<RentalJob[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"jobs" | "bookings">("jobs");

  useEffect(() => {
    api
      .getMe()
      .then((me) => {
        if (me.role !== "business" && me.role !== "admin") {
          router.push("/login");
          return;
        }
        setUser(me);
        loadData();
      })
      .catch(() => router.push("/login"));
  }, [router]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [fetchedJobs, fetchedBookings] = await Promise.all([
        api.listJobs(),
        api.listBookings(),
      ]);
      setJobs(fetchedJobs);
      setBookings(fetchedBookings);
    } catch (err) {
      console.error("Error loading dashboard data:", err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "open":
        return <Badge variant="info">Open for quotes</Badge>;
      case "quoted":
        return <Badge variant="warning">Quotes received</Badge>;
      case "confirmed":
        return <Badge variant="success">Confirmed</Badge>;
      case "in_progress":
        return <Badge variant="warning">In progress</Badge>;
      case "completed":
        return <Badge variant="success">Completed</Badge>;
      case "cancelled":
        return <Badge variant="error">Cancelled</Badge>;
      default:
        return <Badge variant="neutral">{status}</Badge>;
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-canvas">
      <Navbar />

      <main
        id="main-content"
        className="max-w-[1280px] w-full mx-auto px-4 tablet:px-6 desktop:px-10 py-10 tablet:py-12 flex-1"
      >
        <div className="flex flex-col tablet:flex-row tablet:items-center justify-between gap-4 border-b border-hairline-soft pb-6">
          <div>
            <h1 className="text-[1.75rem] font-bold leading-[1.43] text-ink">
              Business portal
            </h1>
            <p className="text-sm text-muted mt-1">
              {user ? `${user.name} · ` : ""}Manage heavy vehicle rental
              postings and track active fleet deliveries
            </p>
          </div>
          <Link href="/business/jobs/new">
            <Button variant="primary" size="md">
              <Plus aria-hidden="true" className="w-4 h-4" />
              <span>Post new rental job</span>
            </Button>
          </Link>
        </div>

        {/* Underline Tabs */}
        <div
          role="tablist"
          aria-label="Business portal sections"
          className="flex items-center gap-8 border-b border-hairline-soft mt-6 overflow-x-auto"
        >
          <button
            type="button"
            role="tab"
            id="tab-jobs"
            aria-selected={activeTab === "jobs"}
            onClick={() => setActiveTab("jobs")}
            className={`mimu-tab-indicator pb-3.5 text-sm font-semibold whitespace-nowrap transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink ${
              activeTab === "jobs"
                ? "text-ink"
                : "text-muted hover:text-ink"
            }`}
          >
            My job postings ({jobs.length})
          </button>
          <button
            type="button"
            role="tab"
            id="tab-bookings"
            aria-selected={activeTab === "bookings"}
            onClick={() => setActiveTab("bookings")}
            className={`mimu-tab-indicator pb-3.5 text-sm font-semibold whitespace-nowrap transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink ${
              activeTab === "bookings"
                ? "text-ink"
                : "text-muted hover:text-ink"
            }`}
          >
            Active &amp; past bookings ({bookings.length})
          </button>
        </div>

        {loading ? (
          <div className="py-20 text-center text-muted text-sm">
            Loading dashboard records...
          </div>
        ) : (
          <>
            <div
              role="tabpanel"
              aria-labelledby="tab-jobs"
              hidden={activeTab !== "jobs"}
              className="mt-6"
            >
              {jobs.length === 0 ? (
                <div className="bg-surface-soft border border-hairline rounded-md p-12 text-center">
                  <p className="text-base font-semibold text-ink">
                    No rental jobs posted yet
                  </p>
                  <p className="text-sm text-muted mt-1 max-w-md mx-auto">
                    Create your first job posting to receive competitive bids
                    from verified fleet owners.
                  </p>
                  <Link
                    href="/business/jobs/new"
                    className="inline-block mt-5"
                  >
                    <Button variant="secondary" size="sm">
                      Post a job now
                    </Button>
                  </Link>
                </div>
              ) : (
                <div className="space-y-4">
                  {jobs.map((job) => (
                    <div
                      key={job.id}
                      className="bg-canvas border border-hairline rounded-md p-6 hover:shadow-card-float transition-shadow flex flex-col desktop:flex-row items-start desktop:items-center justify-between gap-4"
                    >
                      <div className="space-y-1.5 min-w-0">
                        <div className="flex flex-wrap items-center gap-3">
                          <span className="font-semibold text-base text-ink">
                            Job #{job.id}: {job.route_or_site}
                          </span>
                          {getStatusBadge(job.status)}
                        </div>
                        <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-muted">
                          <span className="inline-flex items-center gap-1.5 uppercase font-medium text-ink">
                            <Truck aria-hidden="true" className="w-4 h-4 text-muted" />
                            {job.vehicle_type}
                          </span>
                          <span className="inline-flex items-center gap-1.5">
                            <Calendar aria-hidden="true" className="w-4 h-4" />
                            Start date: {job.start_date}
                          </span>
                        </div>
                        {job.details && (
                          <p className="text-sm text-body line-clamp-1">
                            {job.details}
                          </p>
                        )}
                      </div>

                      <div className="flex items-center gap-4 w-full desktop:w-auto justify-between desktop:justify-end shrink-0">
                        <span className="text-xs font-medium text-muted bg-surface-soft px-3 py-1.5 rounded-full border border-hairline-soft">
                          {job.quote_count || 0} quotes received
                        </span>
                        <Link href={`/business/jobs/${job.id}`}>
                          <Button variant="secondary" size="sm">
                            View quotes
                          </Button>
                        </Link>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div
              role="tabpanel"
              aria-labelledby="tab-bookings"
              hidden={activeTab !== "bookings"}
              className="mt-6"
            >
              {bookings.length === 0 ? (
                <div className="bg-surface-soft border border-hairline rounded-md p-12 text-center">
                  <p className="text-base font-semibold text-ink">
                    No active bookings found
                  </p>
                  <p className="text-sm text-muted mt-1 max-w-md mx-auto">
                    Once you accept a quote from a vehicle owner, your confirmed
                    booking and delivery status will appear here.
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  {bookings.map((b) => (
                    <div
                      key={b.id}
                      className="bg-canvas border border-hairline rounded-md p-6 hover:shadow-card-float transition-shadow flex flex-col desktop:flex-row items-start desktop:items-center justify-between gap-4"
                    >
                      <div className="space-y-1.5">
                        <div className="flex flex-wrap items-center gap-3">
                          <span className="font-semibold text-base text-ink">
                            Booking #{b.id}{" "}
                            {b.job ? `(${b.job.route_or_site})` : ""}
                          </span>
                          {getStatusBadge(b.status)}
                        </div>
                        <p className="text-sm text-muted">
                          Contract agreed amount:{" "}
                          <span className="font-semibold text-ink text-base">
                            ৳{b.price?.toFixed(2) || "N/A"}
                          </span>
                        </p>
                        {b.delivery_proof && (
                          <p className="text-xs text-ink font-medium inline-flex items-center gap-1.5">
                            <CheckCircle2
                              aria-hidden="true"
                              className="w-3.5 h-3.5 text-primary"
                            />
                            <span>Delivery proof submitted: {b.delivery_proof}</span>
                          </p>
                        )}
                      </div>

                      <div className="flex items-center gap-3">
                        {b.status === "in_progress" && b.delivery_proof && (
                          <Button
                            variant="primary"
                            size="sm"
                            onClick={async () => {
                              try {
                                await api.confirmDelivery(b.id);
                                loadData();
                              } catch (err: any) {
                                alert(
                                  err.message || "Failed to confirm delivery"
                                );
                              }
                            }}
                          >
                            Confirm delivery &amp; conclude
                          </Button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </main>

      <Footer />
    </div>
  );
}
