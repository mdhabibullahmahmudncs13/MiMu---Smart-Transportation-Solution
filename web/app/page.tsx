"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Search,
  Heart,
  Star,
  Car,
  Bike,
  Truck,
  Bus,
  HardHat,
  Sparkles,
  ArrowRight,
  MapPin,
} from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Badge } from "@/components/Badge";
import { Button } from "@/components/Button";

type FleetCategory = "all" | "ride" | "truck" | "bus" | "industrial";

interface FleetListing {
  id: string;
  title: string;
  corridor: string;
  availability: string;
  rate: string;
  unit: string;
  rating: string;
  category: Exclude<FleetCategory, "all">;
  badge?: string;
  href: string;
  tone: string;
  iconName: "bike" | "car" | "truck" | "bus" | "industrial";
}

const CATEGORIES: {
  id: FleetCategory;
  label: string;
  icon: typeof Sparkles;
}[] = [
  { id: "all", label: "All fleets", icon: Sparkles },
  { id: "ride", label: "Commute rides", icon: Car },
  { id: "truck", label: "Cargo trucks", icon: Truck },
  { id: "bus", label: "Corporate buses", icon: Bus },
  { id: "industrial", label: "Heavy equipment", icon: HardHat },
];

const FEATURED_LISTINGS: FleetListing[] = [
  {
    id: "dhaka-express-car",
    title: "Sedan Commute · Mirpur to Motijheel",
    corridor: "Verified AC cars · 3–5s live GPS",
    availability: "Instant driver match",
    rate: "৳340",
    unit: "avg trip",
    rating: "4.92",
    category: "ride",
    badge: "Guest favorite",
    href: "/login",
    tone: "from-[#f7f7f7] to-[#ebebeb]",
    iconName: "car",
  },
  {
    id: "city-bike-commute",
    title: "Express Bike · Dhanmondi to Banani",
    corridor: "Beat rush-hour traffic · Helmet included",
    availability: "2 min pickup",
    rate: "৳115",
    unit: "avg trip",
    rating: "4.88",
    category: "ride",
    badge: "Guest favorite",
    href: "/login",
    tone: "from-[#f7f7f7] to-[#f2f2f2]",
    iconName: "bike",
  },
  {
    id: "ctg-freight-truck",
    title: "15-Ton Covered Cargo Truck",
    corridor: "Chittagong Port to Gazipur EPZ",
    availability: "Escrow-protected quotes",
    rate: "৳24,500",
    unit: "dispatch",
    rating: "4.95",
    category: "truck",
    badge: "Guest favorite",
    href: "/business/jobs/new?vehicle_type=truck",
    tone: "from-[#f7f7f7] to-[#ebebeb]",
    iconName: "truck",
  },
  {
    id: "corporate-shuttle-bus",
    title: "40-Seat AC Corporate Shuttle Bus",
    corridor: "Uttara Sector 7 to Savar Industrial",
    availability: "Daily & monthly contracts",
    rate: "৳14,000",
    unit: "day",
    rating: "4.86",
    category: "bus",
    href: "/business/jobs/new?vehicle_type=bus",
    tone: "from-[#f7f7f7] to-[#f2f2f2]",
    iconName: "bus",
  },
  {
    id: "hydraulic-crane-site",
    title: "25-Ton Mobile Hydraulic Crane",
    corridor: "Purbachal & Narayanganj Sites",
    availability: "Certified operator included",
    rate: "৳38,000",
    unit: "shift",
    rating: "4.91",
    category: "industrial",
    badge: "Guest favorite",
    href: "/business/jobs/new?vehicle_type=industrial",
    tone: "from-[#f7f7f7] to-[#ebebeb]",
    iconName: "industrial",
  },
  {
    id: "flatbed-steel-carrier",
    title: "Long-Bed Trailer · Ashulia Corridor",
    corridor: "Heavy machinery & container haul",
    availability: "Photo proof of delivery",
    rate: "৳29,000",
    unit: "dispatch",
    rating: "4.84",
    category: "truck",
    href: "/business/jobs/new?vehicle_type=truck",
    tone: "from-[#f7f7f7] to-[#f2f2f2]",
    iconName: "truck",
  },
  {
    id: "airport-executive-car",
    title: "Executive Sedan · HSIA Airport Link",
    corridor: "Gulshan, Baridhara & Banani",
    availability: "24/7 scheduled pickup",
    rate: "৳620",
    unit: "trip",
    rating: "4.94",
    category: "ride",
    badge: "Guest favorite",
    href: "/login",
    tone: "from-[#f7f7f7] to-[#ebebeb]",
    iconName: "car",
  },
  {
    id: "concrete-mixer-fleet",
    title: "Transit Concrete Mixer (8 m³)",
    corridor: "Dhaka Metro & Keraniganj Zone",
    availability: "Verified fleet documentation",
    rate: "৳19,500",
    unit: "day",
    rating: "4.89",
    category: "industrial",
    href: "/business/jobs/new?vehicle_type=industrial",
    tone: "from-[#f7f7f7] to-[#f2f2f2]",
    iconName: "industrial",
  },
];

const CORRIDOR_HUBS = [
  { city: "Mirpur 10", sub: "Bike & Car commutes" },
  { city: "Dhanmondi 27", sub: "Everyday city rides" },
  { city: "Chittagong Port", sub: "15-ton cargo trucks" },
  { city: "Gazipur EPZ", sub: "Factory fleet rentals" },
  { city: "Uttara Sector 7", sub: "Corporate shuttle buses" },
  { city: "Narayanganj", sub: "Flatbed & river freight" },
  { city: "Gulshan 2", sub: "Executive sedan rides" },
  { city: "Savar Industrial", sub: "Staff transit coaches" },
  { city: "Ashulia Corridor", sub: "Garment export haulage" },
  { city: "Purbachal", sub: "Cranes & site mixers" },
  { city: "Sylhet Hub", sub: "Intercity charter buses" },
  { city: "Khulna Port", sub: "Heavy container trailers" },
];

function ListingIcon({ name }: { name: FleetListing["iconName"] }) {
  const cls = "w-14 h-14 text-ink/80";
  switch (name) {
    case "bike":
      return <Bike aria-hidden="true" className={cls} strokeWidth={1.5} />;
    case "car":
      return <Car aria-hidden="true" className={cls} strokeWidth={1.5} />;
    case "truck":
      return <Truck aria-hidden="true" className={cls} strokeWidth={1.5} />;
    case "bus":
      return <Bus aria-hidden="true" className={cls} strokeWidth={1.5} />;
    case "industrial":
      return <HardHat aria-hidden="true" className={cls} strokeWidth={1.5} />;
  }
}

export default function HomePage() {
  const router = useRouter();
  const [routeQuery, setRouteQuery] = useState("");
  const [startDate, setStartDate] = useState("");
  const [selectedCategory, setSelectedCategory] =
    useState<FleetCategory>("all");
  const [savedIds, setSavedIds] = useState<Record<string, boolean>>({});

  const filteredListings = useMemo(() => {
    return FEATURED_LISTINGS.filter((item) => {
      const matchesCat =
        selectedCategory === "all" || item.category === selectedCategory;
      const q = routeQuery.trim().toLowerCase();
      const matchesQuery =
        !q ||
        item.title.toLowerCase().includes(q) ||
        item.corridor.toLowerCase().includes(q);
      return matchesCat && matchesQuery;
    });
  }, [selectedCategory, routeQuery]);

  const toggleSave = (id: string) => {
    setSavedIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const params = new URLSearchParams();
    if (routeQuery.trim()) params.set("route", routeQuery.trim());
    if (startDate) params.set("start_date", startDate);
    if (selectedCategory === "truck" || selectedCategory === "bus" || selectedCategory === "industrial") {
      params.set("vehicle_type", selectedCategory);
    }
    const qs = params.toString();
    router.push(qs ? `/business/jobs/new?${qs}` : "/business");
  };

  return (
    <div className="flex-1 flex flex-col bg-canvas">
      <Navbar />

      <main id="main-content" className="flex-1">
        {/* Global Search Bar Band */}
        <section className="max-w-[1280px] mx-auto px-4 tablet:px-6 desktop:px-10 pt-6 pb-8 border-b border-hairline-soft">
          <search>
            <form
              onSubmit={handleSearchSubmit}
              aria-label="Search routes and rental fleets"
              className="max-w-[850px] mx-auto rounded-full bg-canvas border border-hairline shadow-card-float p-2 flex flex-col tablet:flex-row tablet:items-center gap-2 tablet:gap-0"
            >
              {/* Segment 1: Where */}
              <div className="flex-1 px-5 py-2 tablet:border-r tablet:border-hairline min-w-0">
                <label
                  htmlFor="search-route"
                  className="block text-xs font-semibold text-ink"
                >
                  Where
                </label>
                <input
                  id="search-route"
                  name="route"
                  type="text"
                  value={routeQuery}
                  onChange={(e) => setRouteQuery(e.target.value)}
                  placeholder="Search corridors or sites"
                  className="w-full bg-transparent text-sm text-ink placeholder:text-muted focus:outline-none truncate"
                />
              </div>

              {/* Segment 2: When */}
              <div className="flex-1 px-5 py-2 tablet:border-r tablet:border-hairline min-w-0">
                <label
                  htmlFor="search-date"
                  className="block text-xs font-semibold text-ink"
                >
                  When
                </label>
                <input
                  id="search-date"
                  name="start_date"
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full bg-transparent text-sm text-ink focus:outline-none"
                />
              </div>

              {/* Segment 3: Vehicle */}
              <div className="flex-1 px-5 py-2 min-w-0">
                <label
                  htmlFor="search-fleet"
                  className="block text-xs font-semibold text-ink"
                >
                  Who &amp; Fleet
                </label>
                <select
                  id="search-fleet"
                  name="vehicle_type"
                  value={selectedCategory}
                  onChange={(e) =>
                    setSelectedCategory(e.target.value as FleetCategory)
                  }
                  className="w-full bg-transparent text-sm text-ink focus:outline-none"
                >
                  <option value="all">Any ride or fleet</option>
                  <option value="ride">Bike &amp; Car ride</option>
                  <option value="truck">Cargo Truck</option>
                  <option value="bus">Corporate Bus</option>
                  <option value="industrial">Industrial Equipment</option>
                </select>
              </div>

              {/* Search Orb */}
              <div className="flex justify-end px-2 tablet:px-0 tablet:pr-1">
                <button
                  type="submit"
                  aria-label="Search routes and post rental job"
                  className="w-full tablet:w-12 h-12 rounded-full bg-primary hover:bg-primary-active active:bg-primary-active text-on-primary inline-flex items-center justify-center gap-2 transition-colors shrink-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
                >
                  <Search aria-hidden="true" className="w-5 h-5" />
                  <span className="tablet:hidden text-sm font-medium">
                    Search
                  </span>
                </button>
              </div>
            </form>
          </search>

          {/* Category Strip */}
          <div
            role="tablist"
            aria-label="Fleet categories"
            className="mt-6 flex items-center gap-6 overflow-x-auto pb-1"
          >
            {CATEGORIES.map((cat) => {
              const Icon = cat.icon;
              const isSelected = selectedCategory === cat.id;
              return (
                <button
                  key={cat.id}
                  type="button"
                  role="tab"
                  aria-selected={isSelected}
                  onClick={() => setSelectedCategory(cat.id)}
                  className={`mimu-tab-indicator flex items-center gap-2 pb-3 pt-1 text-sm font-medium whitespace-nowrap shrink-0 transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink ${
                    isSelected ? "text-ink font-semibold" : "text-muted hover:text-ink"
                  }`}
                >
                  <Icon aria-hidden="true" className="w-4 h-4" />
                  <span>{cat.label}</span>
                </button>
              );
            })}
          </div>
        </section>

        {/* Marketplace Showcase Section */}
        <section className="max-w-[1280px] mx-auto px-4 tablet:px-6 desktop:px-10 py-12 desktop:py-section">
          <div className="flex flex-col tablet:flex-row tablet:items-end justify-between gap-4 mb-8">
            <div>
              <h1 className="text-[1.75rem] font-bold leading-[1.43] text-ink">
                Inspiration for future journeys &amp; fleet rentals
              </h1>
              <p className="text-base text-muted mt-1">
                Book everyday bike and car rides on mobile, or hire verified heavy
                trucks, buses, and machinery with escrow protection.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-3 shrink-0">
              <Link href="/business/jobs/new">
                <Button variant="primary" size="md">
                  Post a rental job
                </Button>
              </Link>
              <Link href="/business">
                <Button variant="secondary" size="md">
                  Business portal
                </Button>
              </Link>
            </div>
          </div>

          {filteredListings.length === 0 ? (
            <div className="rounded-md border border-hairline bg-surface-soft p-10 text-center">
              <p className="text-base font-semibold text-ink">
                No routes matched &ldquo;{routeQuery}&rdquo;
              </p>
              <p className="text-sm text-muted mt-1">
                Post a custom rental job directly and receive bids from verified
                operators.
              </p>
              <div className="mt-5 flex justify-center gap-3">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => {
                    setRouteQuery("");
                    setSelectedCategory("all");
                  }}
                >
                  Reset filters
                </Button>
                <Link href="/business/jobs/new">
                  <Button variant="pill" size="sm">
                    Post custom job
                  </Button>
                </Link>
              </div>
            </div>
          ) : (
            <div className="grid grid-cols-1 tablet:grid-cols-2 desktop:grid-cols-4 gap-6 tablet:gap-4">
              {filteredListings.map((item) => {
                const isSaved = Boolean(savedIds[item.id]);
                return (
                  <article
                    key={item.id}
                    className="group rounded-md transition-shadow duration-150 hover:shadow-card-float p-2 -m-2"
                  >
                    {/* Property-card photo plate */}
                    <div
                      className={`relative aspect-square rounded-md overflow-hidden bg-gradient-to-br ${item.tone} border border-hairline-soft flex flex-col items-center justify-center p-6`}
                    >
                      {item.badge && (
                        <div className="absolute top-3 left-3 z-10">
                          <Badge variant="favorite">{item.badge}</Badge>
                        </div>
                      )}

                      <button
                        type="button"
                        onClick={() => toggleSave(item.id)}
                        aria-pressed={isSaved}
                        aria-label={
                          isSaved
                            ? `Remove ${item.title} from saved`
                            : `Save ${item.title}`
                        }
                        className="absolute top-3 right-3 z-10 w-8 h-8 rounded-full bg-canvas/90 hover:bg-canvas flex items-center justify-center shadow-card-float transition-transform active:scale-95 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
                      >
                        <Heart
                          aria-hidden="true"
                          className={`w-4 h-4 ${
                            isSaved
                              ? "fill-primary text-primary"
                              : "text-ink"
                          }`}
                        />
                      </button>

                      <div className="w-24 h-24 rounded-full bg-canvas border border-hairline-soft flex items-center justify-center shadow-card-float group-hover:scale-105 transition-transform duration-200">
                        <ListingIcon name={item.iconName} />
                      </div>
                      <span className="mt-4 inline-flex items-center gap-1.5 text-xs font-medium text-muted bg-canvas/80 px-3 py-1 rounded-full border border-hairline-soft">
                        <MapPin aria-hidden="true" className="w-3.5 h-3.5" />
                        <span>{item.availability}</span>
                      </span>
                    </div>

                    {/* 4-line Card Meta */}
                    <Link
                      href={item.href}
                      className="block pt-3 space-y-0.5 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink rounded-sm"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <h2 className="text-base font-semibold leading-[1.25] text-ink line-clamp-1">
                          {item.title}
                        </h2>
                        <span className="inline-flex items-center gap-1 text-sm text-ink shrink-0">
                          <Star
                            aria-hidden="true"
                            className="w-3.5 h-3.5 fill-ink text-ink"
                          />
                          <span>{item.rating}</span>
                        </span>
                      </div>
                      <p className="text-sm leading-[1.43] text-muted line-clamp-1">
                        {item.corridor}
                      </p>
                      <p className="text-sm leading-[1.43] text-muted">
                        {item.availability}
                      </p>
                      <p className="text-sm leading-[1.43] text-ink pt-1">
                        <span className="font-semibold underline decoration-hairline underline-offset-2">
                          {item.rate}
                        </span>{" "}
                        <span className="text-muted">{item.unit}</span>
                      </p>
                    </Link>
                  </article>
                );
              })}
            </div>
          )}
        </section>

        {/* City / Corridor Link Grid */}
        <section className="bg-surface-soft border-t border-hairline-soft">
          <div className="max-w-[1280px] mx-auto px-4 tablet:px-6 desktop:px-10 py-12 desktop:py-section">
            <div className="flex items-center justify-between gap-4 mb-6">
              <h2 className="text-[1.3125rem] font-bold leading-[1.43] text-ink">
                Popular corridors &amp; logistics hubs
              </h2>
              <Link
                href="/business/jobs/new"
                className="inline-flex items-center gap-1 text-sm font-medium text-ink hover:underline"
              >
                <span>Post route</span>
                <ArrowRight aria-hidden="true" className="w-4 h-4" />
              </Link>
            </div>

            <div className="grid grid-cols-1 tablet:grid-cols-3 desktop:grid-cols-6 gap-4">
              {CORRIDOR_HUBS.map((hub) => (
                <Link
                  key={hub.city}
                  href={`/business/jobs/new?route=${encodeURIComponent(hub.city)}`}
                  className="block py-2 rounded-sm hover:bg-canvas px-2 -mx-2 transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
                >
                  <div className="text-base font-semibold leading-[1.25] text-ink">
                    {hub.city}
                  </div>
                  <div className="text-sm leading-[1.43] text-muted">
                    {hub.sub}
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
