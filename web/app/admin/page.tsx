"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Button } from "@/components/Button";
import { Badge } from "@/components/Badge";
import { ModalDialog } from "@/components/ModalDialog";
import {
  api,
  DocumentVerification,
  Booking,
  AdminReport,
  User,
} from "@/lib/api";

export default function AdminPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [reports, setReports] = useState<AdminReport | null>(null);
  const [verifications, setVerifications] = useState<DocumentVerification[]>(
    []
  );
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [activeTab, setActiveTab] = useState<
    "verifications" | "bookings" | "reports"
  >("verifications");
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState<number | null>(null);
  const [actionError, setActionError] = useState("");

  // Accessible rejection dialog state
  const [rejectDocId, setRejectDocId] = useState<number | null>(null);
  const [rejectReason, setRejectReason] = useState("");

  useEffect(() => {
    api
      .getMe()
      .then((me) => {
        if (me.role !== "admin") {
          router.push("/login");
          return;
        }
        setCurrentUser(me);
        loadAdminData();
      })
      .catch(() => router.push("/login"));
  }, [router]);

  const loadAdminData = async () => {
    setLoading(true);
    try {
      const [reportsData, queueData, bookingsData] = await Promise.all([
        api.getAdminReports(),
        api.getVerificationQueue(),
        api.getAdminBookings(),
      ]);
      setReports(reportsData);
      setVerifications(queueData);
      setBookings(bookingsData);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (docId: number) => {
    setActionError("");
    setActionLoading(docId);
    try {
      await api.approveDocument(docId);
      await loadAdminData();
    } catch (err: any) {
      setActionError(err.message || "Approval failed");
    } finally {
      setActionLoading(null);
    }
  };

  const handleConfirmReject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!rejectDocId || !rejectReason.trim()) return;
    const docId = rejectDocId;
    const reason = rejectReason.trim();
    setRejectDocId(null);
    setRejectReason("");
    setActionError("");
    setActionLoading(docId);

    try {
      await api.rejectDocument(docId, reason);
      await loadAdminData();
    } catch (err: any) {
      setActionError(err.message || "Rejection failed");
    } finally {
      setActionLoading(null);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-canvas">
      <Navbar />

      <main
        id="main-content"
        className="max-w-[1280px] w-full mx-auto px-4 tablet:px-6 desktop:px-10 py-10 tablet:py-12 flex-1"
      >
        <div className="border-b border-hairline-soft pb-6">
          <h1 className="text-[1.75rem] font-bold leading-[1.43] text-ink">
            Administrative oversight
          </h1>
          <p className="text-sm text-muted mt-1">
            {currentUser ? `${currentUser.name} · ` : ""}Review driver &amp;
            owner documents, audit live bookings, and inspect system KPIs
          </p>
        </div>

        {/* Admin Underline Tabs */}
        <div
          role="tablist"
          aria-label="Administrative sections"
          className="flex items-center gap-8 border-b border-hairline-soft mt-6 overflow-x-auto"
        >
          <button
            type="button"
            role="tab"
            id="tab-verifications"
            aria-selected={activeTab === "verifications"}
            onClick={() => setActiveTab("verifications")}
            className={`mimu-tab-indicator pb-3.5 text-sm font-semibold whitespace-nowrap transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink ${
              activeTab === "verifications"
                ? "text-ink"
                : "text-muted hover:text-ink"
            }`}
          >
            Verification queue (
            {verifications.filter((v) => v.status === "pending").length}{" "}
            pending)
          </button>
          <button
            type="button"
            role="tab"
            id="tab-admin-bookings"
            aria-selected={activeTab === "bookings"}
            onClick={() => setActiveTab("bookings")}
            className={`mimu-tab-indicator pb-3.5 text-sm font-semibold whitespace-nowrap transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink ${
              activeTab === "bookings"
                ? "text-ink"
                : "text-muted hover:text-ink"
            }`}
          >
            System bookings audit ({bookings.length})
          </button>
          <button
            type="button"
            role="tab"
            id="tab-reports"
            aria-selected={activeTab === "reports"}
            onClick={() => setActiveTab("reports")}
            className={`mimu-tab-indicator pb-3.5 text-sm font-semibold whitespace-nowrap transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink ${
              activeTab === "reports"
                ? "text-ink"
                : "text-muted hover:text-ink"
            }`}
          >
            Platform analytics &amp; financials
          </button>
        </div>

        {actionError && (
          <div
            role="alert"
            className="mt-6 p-3.5 bg-red-50 text-error text-sm rounded-sm border border-error/25 flex items-start gap-2.5"
          >
            <AlertCircle
              aria-hidden="true"
              className="w-4 h-4 mt-0.5 shrink-0"
            />
            <span>{actionError}</span>
          </div>
        )}

        {loading ? (
          <div className="py-20 text-center text-muted text-sm">
            Loading administrative console...
          </div>
        ) : (
          <>
            <div
              role="tabpanel"
              aria-labelledby="tab-verifications"
              hidden={activeTab !== "verifications"}
              className="mt-6 space-y-4"
            >
              {verifications.length === 0 ? (
                <div className="bg-surface-soft border border-hairline rounded-md p-10 text-center text-muted text-sm">
                  No documents waiting for verification.
                </div>
              ) : (
                verifications.map((doc) => (
                  <div
                    key={doc.id}
                    className="bg-canvas border border-hairline rounded-md p-6 hover:shadow-card-float transition-shadow flex flex-col tablet:flex-row items-start tablet:items-center justify-between gap-4"
                  >
                    <div className="space-y-1.5">
                      <div className="flex flex-wrap items-center gap-3">
                        <span className="font-semibold text-base text-ink capitalize">
                          {doc.doc_type.replace("_", " ")}
                        </span>
                        <Badge
                          variant={
                            doc.status === "approved"
                              ? "success"
                              : doc.status === "rejected"
                              ? "error"
                              : "warning"
                          }
                        >
                          {doc.status}
                        </Badge>
                      </div>
                      <p className="text-sm text-muted">
                        User #{doc.user_id}
                        {doc.vehicle_id ? ` · Vehicle #${doc.vehicle_id}` : ""}{" "}
                        · Uploaded{" "}
                        {new Date(doc.created_at).toLocaleDateString()}
                      </p>
                      {doc.reject_reason && (
                        <p className="text-xs text-error font-medium">
                          Rejection reason: {doc.reject_reason}
                        </p>
                      )}
                    </div>

                    <div className="flex items-center gap-3 w-full tablet:w-auto justify-end">
                      {doc.status === "pending" && (
                        <>
                          <Button
                            variant="primary"
                            size="sm"
                            disabled={actionLoading === doc.id}
                            onClick={() => handleApprove(doc.id)}
                          >
                            Approve
                          </Button>
                          <Button
                            variant="secondary"
                            size="sm"
                            disabled={actionLoading === doc.id}
                            onClick={() => {
                              setRejectReason("");
                              setRejectDocId(doc.id);
                            }}
                          >
                            Reject
                          </Button>
                        </>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>

            <div
              role="tabpanel"
              aria-labelledby="tab-admin-bookings"
              hidden={activeTab !== "bookings"}
              className="mt-6 space-y-4"
            >
              {bookings.length === 0 ? (
                <div className="bg-surface-soft border border-hairline rounded-md p-10 text-center text-muted text-sm">
                  No bookings in platform audit history.
                </div>
              ) : (
                bookings.map((b) => (
                  <div
                    key={b.id}
                    className="bg-canvas border border-hairline rounded-md p-6 hover:shadow-card-float transition-shadow flex flex-col tablet:flex-row items-start tablet:items-center justify-between gap-4"
                  >
                    <div>
                      <div className="flex flex-wrap items-center gap-3">
                        <span className="font-semibold text-base text-ink">
                          Booking #{b.id} (Job #{b.job_id})
                        </span>
                        <Badge
                          variant={
                            b.status === "completed"
                              ? "success"
                              : b.status === "confirmed"
                              ? "info"
                              : "warning"
                          }
                        >
                          {b.status}
                        </Badge>
                      </div>
                      <p className="text-sm text-muted mt-1">
                        Agreed price: ৳{b.price?.toFixed(2) || "0.00"} · Created{" "}
                        {new Date(b.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    {b.delivery_proof && (
                      <Badge variant="neutral">Proof on file</Badge>
                    )}
                  </div>
                ))
              )}
            </div>

            <div
              role="tabpanel"
              aria-labelledby="tab-reports"
              hidden={activeTab !== "reports"}
              className="mt-6 grid grid-cols-1 tablet:grid-cols-2 desktop:grid-cols-4 gap-4"
            >
              <div className="bg-canvas p-6 rounded-md border border-hairline">
                <span className="text-sm font-medium text-muted">
                  Total registered
                </span>
                <p className="text-[1.75rem] font-bold text-ink mt-1">
                  {reports?.total_users || 0} users
                </p>
              </div>
              <div className="bg-canvas p-6 rounded-md border border-hairline">
                <span className="text-sm font-medium text-muted">
                  Fleet &amp; drivers online
                </span>
                <p className="text-[1.75rem] font-bold text-ink mt-1">
                  {reports?.active_drivers_online || 0} /{" "}
                  {reports?.total_drivers || 0}
                </p>
              </div>
              <div className="bg-canvas p-6 rounded-md border border-hairline">
                <span className="text-sm font-medium text-muted">
                  Completed rides
                </span>
                <p className="text-[1.75rem] font-bold text-ink mt-1">
                  {reports?.total_rides_completed || 0} trips
                </p>
              </div>
              <div className="bg-canvas p-6 rounded-md border border-hairline">
                <span className="text-sm font-medium text-muted">
                  Platform fees (10%)
                </span>
                <p className="text-[1.75rem] font-bold text-primary mt-1">
                  ৳{reports?.total_platform_fees.toFixed(2) || "0.00"}
                </p>
              </div>
            </div>
          </>
        )}
      </main>

      <ModalDialog
        open={rejectDocId !== null}
        title="Reject verification document"
        onClose={() => setRejectDocId(null)}
      >
        <form onSubmit={handleConfirmReject} className="space-y-4">
          <div>
            <label
              htmlFor="reject-reason-input"
              className="block text-sm font-medium text-ink mb-1.5"
            >
              Rejection reason <span aria-hidden="true">*</span>
            </label>
            <textarea
              id="reject-reason-input"
              name="reject_reason"
              required
              rows={3}
              autoFocus
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              placeholder="Explain why the document could not be approved..."
              className="mimu-input min-h-[96px] resize-y"
            />
          </div>
          <div className="flex flex-col-reverse tablet:flex-row justify-end gap-3">
            <Button
              type="button"
              variant="secondary"
              size="sm"
              onClick={() => setRejectDocId(null)}
            >
              Cancel
            </Button>
            <Button type="submit" variant="danger" size="sm">
              Confirm rejection
            </Button>
          </div>
        </form>
      </ModalDialog>

      <Footer />
    </div>
  );
}
