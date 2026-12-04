"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import { AlertCircle, CheckCircle2, ShieldCheck } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Button } from "@/components/Button";
import { Badge } from "@/components/Badge";
import { api, Payment } from "@/lib/api";

export default function CheckoutPage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const router = useRouter();

  const bookingId = Number(params?.id);
  const requestedAmount = Number(searchParams?.get("amount") || "5000");

  const [payment, setPayment] = useState<Payment | null>(null);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (!bookingId) return;

    api
      .initiatePayment({
        booking_id: bookingId,
        amount: requestedAmount,
        type: "rental_advance",
      })
      .then((p) => {
        setPayment(p);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message || "Failed to initialize checkout session");
        setLoading(false);
      });
  }, [bookingId, requestedAmount]);

  const handleConfirm = async () => {
    if (!payment) return;
    setProcessing(true);
    setError("");

    try {
      await api.confirmPayment(payment.id);
      setSuccess(true);
      setTimeout(() => {
        router.push("/business");
      }, 2000);
    } catch (err: any) {
      setError(err.message || "Payment simulation failed");
    } finally {
      setProcessing(false);
    }
  };

  const handleFail = async () => {
    if (!payment) return;
    setProcessing(true);

    try {
      await api.failPayment(payment.id);
      setError("Payment was simulated as DECLINED / FAILED.");
    } catch (err: any) {
      setError(err.message || "Failed to trigger decline");
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-canvas">
      <Navbar />

      <main
        id="main-content"
        className="max-w-lg w-full mx-auto px-4 tablet:px-6 py-12 tablet:py-section flex-1 flex flex-col justify-center"
      >
        <div className="bg-canvas p-6 tablet:p-8 rounded-md border border-hairline shadow-card-float text-center">
          <div className="flex justify-center mb-4">
            <Badge variant="warning">Simulated payment gateway</Badge>
          </div>

          <h1 className="text-[1.375rem] font-semibold leading-[1.18] tracking-[-0.44px] text-ink">
            Deposit advance escrow
          </h1>
          <p className="text-sm text-muted mt-1.5">
            Booking #{bookingId} · Rental advance guarantee held in escrow
          </p>

          {loading ? (
            <div className="py-12 text-muted text-sm">
              Generating secure checkout session...
            </div>
          ) : error ? (
            <div
              role="alert"
              className="my-6 p-4 bg-red-50 text-error text-sm rounded-sm border border-error/25 flex items-start gap-2.5 text-left"
            >
              <AlertCircle
                aria-hidden="true"
                className="w-4 h-4 mt-0.5 shrink-0"
              />
              <span>{error}</span>
            </div>
          ) : success ? (
            <div
              role="status"
              className="my-6 p-4 bg-surface-soft text-ink text-sm rounded-sm border border-hairline font-medium flex items-center justify-center gap-2"
            >
              <CheckCircle2
                aria-hidden="true"
                className="w-4 h-4 text-primary shrink-0"
              />
              <span>
                Advance payment held in escrow! Redirecting to dashboard...
              </span>
            </div>
          ) : (
            <>
              <div className="my-8 py-6 border-y border-hairline-soft">
                <span className="text-xs font-medium text-muted block">
                  Amount to hold
                </span>
                <span className="text-[2.5rem] font-bold leading-[1.1] tracking-[-0.5px] text-ink mt-1 block">
                  ৳{payment?.amount.toFixed(2)}
                </span>
                <span className="text-xs text-muted mt-2 block font-mono">
                  Token: {payment?.checkout_token || "N/A"}
                </span>
              </div>

              <div className="space-y-3">
                <Button
                  variant="primary"
                  className="w-full"
                  disabled={processing}
                  onClick={handleConfirm}
                >
                  {processing
                    ? "Authorizing..."
                    : `Pay ৳${payment?.amount.toFixed(2)} (simulate success)`}
                </Button>
                <Button
                  variant="secondary"
                  className="w-full"
                  disabled={processing}
                  onClick={handleFail}
                >
                  Simulate card decline
                </Button>
                <Link
                  href="/business"
                  className="inline-block pt-2 text-sm font-medium text-ink hover:underline"
                >
                  Cancel and return to dashboard
                </Link>
              </div>

              <p className="mt-6 text-xs text-muted flex items-center justify-center gap-1.5">
                <ShieldCheck aria-hidden="true" className="w-3.5 h-3.5" />
                <span>Simulated payment — not a real transaction.</span>
              </p>
            </>
          )}
        </div>
      </main>

      <Footer />
    </div>
  );
}
