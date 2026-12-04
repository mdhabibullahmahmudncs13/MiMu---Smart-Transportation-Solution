"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { AlertCircle, ArrowLeft } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Button } from "@/components/Button";
import { api } from "@/lib/api";

export default function NewJobPage() {
  const router = useRouter();
  const [vehicleType, setVehicleType] = useState<
    "bus" | "truck" | "industrial"
  >("truck");
  const [routeOrSite, setRouteOrSite] = useState("");
  const [startDate, setStartDate] = useState("");
  const [details, setDetails] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const vType = params.get("vehicle_type");
    const route = params.get("route");
    const date = params.get("start_date");
    if (vType === "bus" || vType === "truck" || vType === "industrial") {
      setVehicleType(vType);
    }
    if (route) setRouteOrSite(route);
    if (date) setStartDate(date);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const job = await api.createJob({
        vehicle_type: vehicleType,
        route_or_site: routeOrSite,
        start_date: startDate,
        details: details || undefined,
      });
      router.push(`/business/jobs/${job.id}`);
    } catch (err: any) {
      setError(err.message || "Failed to post job");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-canvas">
      <Navbar />

      <main
        id="main-content"
        className="max-w-2xl w-full mx-auto px-4 tablet:px-6 py-10 tablet:py-12 flex-1"
      >
        <Link
          href="/business"
          className="inline-flex items-center gap-2 text-sm font-medium text-ink hover:underline mb-6"
        >
          <ArrowLeft aria-hidden="true" className="w-4 h-4" />
          <span>Back to business portal</span>
        </Link>

        <div className="bg-canvas p-6 tablet:p-8 rounded-md border border-hairline shadow-card-float">
          <div className="border-b border-hairline-soft pb-4 mb-6">
            <h1 className="text-[1.375rem] font-semibold leading-[1.18] tracking-[-0.44px] text-ink">
              Post a heavy rental job
            </h1>
            <p className="text-sm text-muted mt-1">
              Request competitive quotes from verified fleet operators
            </p>
          </div>

          {error && (
            <div
              role="alert"
              className="mb-5 p-3.5 bg-red-50 text-error text-sm rounded-sm border border-error/25 flex items-start gap-2.5"
            >
              <AlertCircle
                aria-hidden="true"
                className="w-4 h-4 mt-0.5 shrink-0"
              />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label
                htmlFor="job-vehicle-type"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Vehicle type required <span aria-hidden="true">*</span>
              </label>
              <select
                id="job-vehicle-type"
                name="vehicle_type"
                value={vehicleType}
                onChange={(e) =>
                  setVehicleType(
                    e.target.value as "bus" | "truck" | "industrial"
                  )
                }
                className="mimu-input"
              >
                <option value="truck">Truck (Freight, Cargo, Flatbed)</option>
                <option value="bus">
                  Bus (Passenger, Commuter, Corporate Transit)
                </option>
                <option value="industrial">
                  Industrial (Cranes, Excavators, Concrete Mixers)
                </option>
              </select>
            </div>

            <div>
              <label
                htmlFor="job-route"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Route or operational site <span aria-hidden="true">*</span>
              </label>
              <input
                id="job-route"
                name="route_or_site"
                type="text"
                required
                value={routeOrSite}
                onChange={(e) => setRouteOrSite(e.target.value)}
                placeholder="e.g. Chittagong Port to Gazipur Industrial Zone"
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Please specify the route or operational site.</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="job-start-date"
                className="block text-sm font-medium text-ink mb-1.5"
              >
                Required start date <span aria-hidden="true">*</span>
              </label>
              <input
                id="job-start-date"
                name="start_date"
                type="date"
                required
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="mimu-input"
              />
              <div className="mimu-error-msg">
                <AlertCircle aria-hidden="true" className="w-4 h-4 shrink-0" />
                <span>Please select a required start date.</span>
              </div>
            </div>

            <div>
              <label
                htmlFor="job-details"
                className="block text-sm font-medium text-ink mb-1"
              >
                Cargo or operational details (optional)
              </label>
              <span
                id="job-details-hint"
                className="block text-xs text-muted mb-1.5"
              >
                Include weight, loading hours, or site access notes
              </span>
              <textarea
                id="job-details"
                name="details"
                rows={4}
                aria-describedby="job-details-hint"
                value={details}
                onChange={(e) => setDetails(e.target.value)}
                placeholder="Specify cargo weight, special handling, temperature requirements, or site specifications..."
                className="mimu-input min-h-[112px] resize-y"
              />
            </div>

            <div className="flex flex-col-reverse tablet:flex-row items-center justify-end gap-3 pt-2">
              <Link href="/business" className="w-full tablet:w-auto">
                <Button variant="secondary" className="w-full">
                  Cancel
                </Button>
              </Link>
              <Button
                type="submit"
                variant="primary"
                className="w-full tablet:w-auto"
                disabled={loading}
              >
                {loading
                  ? "Publishing job..."
                  : "Publish job to fleet owners"}
              </Button>
            </div>
          </form>
        </div>
      </main>

      <Footer />
    </div>
  );
}
