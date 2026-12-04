# MiMu — Product Requirements Document (PRD)

> **Project:** MiMu – Smart Transportation Solution
> **Author:** MD Habibullah Mahmud (Habib), CSE, NITER
> **Date:** November 2026
> **Version:** 1.0
> **Status:** Draft

---

## Table of Contents

1. [Overview & Goals](#1-overview--goals)
2. [User Personas & Roles](#2-user-personas--roles)
3. [Functional Requirements](#3-functional-requirements)
4. [Non-Functional Requirements](#4-non-functional-requirements)
5. [User Stories & Acceptance Criteria](#5-user-stories--acceptance-criteria)
6. [API Surface Summary](#6-api-surface-summary)
7. [Database Schema Overview](#7-database-schema-overview)
8. [Payment Flow](#8-payment-flow)
9. [Tech Stack & Constraints](#9-tech-stack--constraints)
10. [Out of Scope](#10-out-of-scope)
11. [Risks](#11-risks)
12. [Roadmap & Milestones](#12-roadmap--milestones)

---

## 1. Overview & Goals

### 1.1 Product Summary

MiMu is a unified transportation platform designed for everyday commuters and businesses that need heavy vehicles. It connects:

- **Riders** with nearby verified **Drivers** for bike and car rides.
- **Businesses** (factories, builders, traders) with **Vehicle Owners** who operate buses, trucks, and industrial vehicles for rental jobs.

MiMu handles the entire lifecycle: matching, booking, live tracking, simulated payment, and ratings — all within a single platform.

### 1.2 Context

This is an academic lab project built as a proof-of-concept targeting roughly **150–200 users in one city in Bangladesh**. It is built as:

- One **Python REST API** (backend)
- One **Next.js web app** (admin panel + business dashboard)
- One **Flet (Python) Android app** (riders, drivers, owners)

### 1.3 Goals

| # | Goal |
|---|---|
| G1 | Deliver a complete working **ride flow** (bike & car) from request to rating |
| G2 | Deliver a complete working **rental flow** (bus, truck, industrial) from job post to proof of delivery |
| G3 | Verify drivers, owners and their documents through an **admin panel** |
| G4 | Demonstrate **simulated payments** with advance holding, release, and commission |
| G5 | Provide a stable, versioned REST API that both clients consume |

### 1.4 Problem Gaps Addressed

| Gap | How MiMu Solves It |
|---|---|
| No visibility into prices, availability, or vehicle condition | Searchable listings, live status, and transparent fare display |
| No trust layer for drivers, documents, or cargo handling | Admin-verified documents before any driver or owner goes live |
| Idle vehicle capacity for owners | Rental job board where owners receive and send quotes |
| Paper-based payments | Simulated digital payment flow with advance holding and commission |

---

## 2. User Personas & Roles

Five roles share one account system. The role set at registration determines which screens and API endpoints are accessible.

| Role | Who They Are | Primary Goals |
|---|---|---|
| **Rider** | Daily commuter needing a bike or car | Book rides fast, track driver, pay, rate |
| **Driver** | Bike or car driver | Stay online, accept rides, earn payouts |
| **Vehicle Owner** | Bus/truck/industrial owner or fleet manager | List vehicles, bid on rental jobs, earn payouts |
| **Business** | Factory, builder, or trader needing heavy vehicles | Post rental jobs, compare quotes, pay advance, confirm delivery |
| **Admin** | MiMu internal staff | Verify documents, oversee bookings, resolve disputes |

### 2.1 Persona Details

#### Rider
- Needs a quick, trusted ride.
- Cares about driver ETA, fare transparency, and safety.
- Rates the driver after the ride.

#### Driver
- Wants consistent ride requests.
- Must upload and get documents verified before going online.
- Updates location every 3–5 seconds during active rides.

#### Vehicle Owner
- Has one or more buses, trucks, or industrial vehicles.
- Receives job alerts, sends quotes with pricing, runs jobs, and receives payouts.
- Must be verified before quoting.

#### Business
- Posts rental jobs with vehicle type, route/site, date, and cargo details.
- Compares quotes from multiple owners and accepts the best one.
- Pays an advance that is held until the job starts.

#### Admin
- Reviews and approves/rejects uploaded documents.
- Monitors all bookings and disputes.
- Has access to basic platform reports.

---

## 3. Functional Requirements

### 3.1 Accounts & Verification

| ID | Requirement |
|---|---|
| FR-A1 | Users can register with name, phone, email, password, and role selection |
| FR-A2 | Users can log in and receive a short-lived access token and a refresh token |
| FR-A3 | Refresh tokens renew access tokens without re-login |
| FR-A4 | Drivers and vehicle owners can upload identity and vehicle documents |
| FR-A5 | An admin can approve or reject uploaded documents |
| FR-A6 | Only verified drivers can go online and accept rides |
| FR-A7 | Only verified owners can send quotes on rental jobs |

### 3.2 Ride Flow (Bike & Car)

| ID | Requirement |
|---|---|
| FR-R1 | A rider can request a ride with a pickup point and destination |
| FR-R2 | The system finds nearby online, verified drivers sorted by distance |
| FR-R3 | A driver can accept or ignore a ride request |
| FR-R4 | Once accepted, the rider sees the driver's name, vehicle, and live location |
| FR-R5 | The driver's location is recorded every 3–5 seconds while the ride is active |
| FR-R6 | The driver marks the ride complete; the fare is calculated and payment is initiated |
| FR-R7 | Both rider and driver rate each other after completion |
| FR-R8 | Ride status moves forward only: `requested → accepted → in_progress → completed / cancelled` |

### 3.3 Rental Flow (Bus, Truck, Industrial)

| ID | Requirement |
|---|---|
| FR-J1 | A business can post a rental job with vehicle type, route/site, date, cargo details |
| FR-J2 | Verified owners can browse open jobs and send quotes (price + vehicle) |
| FR-J3 | A business can accept one quote; all other quotes are automatically declined |
| FR-J4 | On quote acceptance, the business pays an advance that is held |
| FR-J5 | The owner starts the job; the advance is released to the owner |
| FR-J6 | The owner updates job status during the job |
| FR-J7 | Delivery is confirmed with proof (photo or code); the balance is paid |
| FR-J8 | Both sides rate each other after completion |
| FR-J9 | Booking status moves forward only: `pending → confirmed → in_progress → completed / cancelled` |

### 3.4 Notifications

| ID | Requirement |
|---|---|
| FR-N1 | Push notifications are sent for: ride match, quote received, quote accepted, job started, delivery confirmed, payment events |
| FR-N2 | In-app notifications mirror all push messages and store read/unread state |

### 3.5 Ratings & Reviews

| ID | Requirement |
|---|---|
| FR-RT1 | Both parties can submit a score (1–5) and optional comment after a ride or rental |
| FR-RT2 | Ratings are visible on driver and owner profiles |

### 3.6 Admin Panel

| ID | Requirement |
|---|---|
| FR-AD1 | Admin can view the document verification queue |
| FR-AD2 | Admin can approve or reject any document with a reason |
| FR-AD3 | Admin can view all bookings and rides with their current status |
| FR-AD4 | Admin can view and act on dispute reports |
| FR-AD5 | Admin can view basic platform reports (counts, revenue, ratings summary) |

---

## 4. Non-Functional Requirements

| Area | Requirement |
|---|---|
| **Performance** | Typical API response under 1 second at 200 concurrent users; location polling every 3–5 seconds |
| **Security** | HTTPS only; bcrypt/argon2 password hashing; JWT with short-lived access tokens; role check on every endpoint; ownership check on every record |
| **Reliability** | All payment and booking state changes are wrapped in database transactions; no state is lost on error |
| **Usability** | Role-based screens; core booking flow completable in a few taps; clear status labels throughout |
| **Compatibility** | Android 8.0 (API 26) and above for the mobile app; current Chrome, Edge, and Safari for the web app |
| **Maintainability** | Versioned API under `/api/v1/`; database migrations for every schema change; automated tests for all core flows |
| **Privacy** | Driver location stored only during active rides; only the minimum personal data required is collected |

---

## 5. User Stories & Acceptance Criteria

### 5.1 Rider

---

**US-001 — Request a Ride**
> *As a Rider, I want to request a bike or car ride so that I can get to my destination.*

**Acceptance Criteria:**
- [ ] Rider can select vehicle type (bike or car), set pickup and destination on a map.
- [ ] Request is submitted and status shows `requested`.
- [ ] Rider sees a loading state while waiting for a driver to accept.
- [ ] If no driver accepts within a timeout, the request can be cancelled.

---

**US-002 — Track My Driver**
> *As a Rider, I want to see my driver's live location on a map so that I know when they will arrive.*

**Acceptance Criteria:**
- [ ] Once a driver accepts, the rider's screen shows the driver's position on a map.
- [ ] The driver marker updates at least every 5 seconds.
- [ ] Driver name and vehicle details are displayed.

---

**US-003 — Pay and Rate**
> *As a Rider, I want to pay for my ride and rate my driver so that the transaction is complete.*

**Acceptance Criteria:**
- [ ] After the driver marks the ride complete, the rider is shown the fare.
- [ ] The rider completes the simulated payment flow.
- [ ] The rider can submit a star rating (1–5) and optional comment.
- [ ] Rating is saved and visible on the driver's profile.

---

### 5.2 Driver

---

**US-004 — Upload Documents and Go Online**
> *As a Driver, I want to upload my documents and go online so that I can receive ride requests.*

**Acceptance Criteria:**
- [ ] Driver can upload identity and vehicle documents from the app.
- [ ] Driver status shows `pending verification` until admin approves.
- [ ] Once approved, the driver can toggle online/offline.
- [ ] Only online, verified drivers appear in the ride-matching pool.

---

**US-005 — Accept a Ride**
> *As a Driver, I want to accept or decline incoming ride requests so that I can manage my workload.*

**Acceptance Criteria:**
- [ ] Driver receives a push notification and in-app alert for new requests.
- [ ] Driver can view pickup location before accepting.
- [ ] Accepting locks the ride; the rider is notified immediately.
- [ ] Declining or ignoring moves the request to the next nearest driver.

---

### 5.3 Business

---

**US-006 — Post a Rental Job**
> *As a Business, I want to post a rental job so that vehicle owners can send me quotes.*

**Acceptance Criteria:**
- [ ] Business can fill in vehicle type, route/site, date, cargo or purpose.
- [ ] Job is published and visible to all verified owners of the matching vehicle type.
- [ ] Business receives a push notification when a new quote arrives.

---

**US-007 — Accept a Quote and Pay Advance**
> *As a Business, I want to accept the best quote and pay an advance so that the job is confirmed.*

**Acceptance Criteria:**
- [ ] Business can compare all received quotes side by side.
- [ ] Accepting one quote automatically declines all others.
- [ ] Business is taken to the simulated checkout for the advance payment.
- [ ] On payment confirmation, job status becomes `confirmed` and the advance is held.

---

### 5.4 Vehicle Owner

---

**US-008 — Send a Quote**
> *As a Vehicle Owner, I want to browse rental jobs and send quotes so that I can win business.*

**Acceptance Criteria:**
- [ ] Owner sees a list of open jobs matching their vehicle type.
- [ ] Owner can submit a price and select which vehicle to offer.
- [ ] Owner receives a notification when their quote is accepted or declined.

---

**US-009 — Start Job and Confirm Delivery**
> *As a Vehicle Owner, I want to start the job and submit delivery proof so that I receive my payout.*

**Acceptance Criteria:**
- [ ] Owner can mark the job as started once the booking is confirmed.
- [ ] Owner can upload a delivery photo or enter a delivery code.
- [ ] On business confirmation, the balance payment is triggered and the payout is calculated.

---

### 5.5 Admin

---

**US-010 — Verify Documents**
> *As an Admin, I want to review and approve or reject uploaded documents so that only verified users can operate.*

**Acceptance Criteria:**
- [ ] Admin sees a queue of pending documents with file previews.
- [ ] Admin can approve or reject with a reason.
- [ ] The user is notified of the decision via push and in-app notification.
- [ ] Rejected users can re-upload corrected documents.

---

## 6. API Surface Summary

All endpoints are under `/api/v1/`. JWT Bearer token required on all authenticated endpoints.

| Group | Method | Endpoint | Who |
|---|---|---|---|
| **Auth** | POST | `/auth/register` | Anyone |
| | POST | `/auth/login` | Anyone |
| | POST | `/auth/refresh` | Any signed-in user |
| **Profile** | GET / PUT | `/me` | Any signed-in user |
| | POST | `/me/documents` | Any signed-in user |
| **Vehicles** | GET / POST | `/vehicles` | Driver, Owner |
| | PUT | `/vehicles/{id}` | Driver, Owner |
| **Rides** | POST | `/rides` | Rider |
| | POST | `/rides/{id}/accept` | Driver |
| | POST | `/rides/{id}/location` | Driver |
| | GET | `/rides/{id}` | Rider, Driver |
| | POST | `/rides/{id}/complete` | Driver |
| **Rental Jobs** | POST | `/jobs` | Business |
| | GET | `/jobs` | Business, Owner |
| | GET | `/jobs/{id}` | Business, Owner |
| **Quotes** | POST | `/jobs/{id}/quotes` | Owner |
| | POST | `/quotes/{id}/accept` | Business |
| **Bookings** | GET | `/bookings` | Owner, Business |
| | POST | `/bookings/{id}/start` | Owner |
| | POST | `/bookings/{id}/deliver` | Owner |
| | POST | `/bookings/{id}/confirm` | Business |
| **Payments** | POST | `/payments/initiate` | Payer |
| | POST | `/payments/{id}/confirm` | Payer |
| | POST | `/payments/{id}/fail` | Payer (test) |
| **Ratings** | POST | `/ratings` | Both sides post-completion |
| **Admin** | GET | `/admin/verifications` | Admin |
| | POST | `/admin/verifications/{id}/approve` | Admin |
| | POST | `/admin/verifications/{id}/reject` | Admin |
| | GET | `/admin/bookings` | Admin |

**Conventions:**
- Errors return `{ "code": "...", "message": "..." }`.
- List endpoints accept `?page=&limit=` query params.
- CORS allows only the Vercel domain and `localhost` for development.

---

## 7. Database Schema Overview

12 core tables. Every table has `id`, `created_at`, `updated_at`. Money uses `DECIMAL(12,2)`, coordinates use `DECIMAL(9,6)`.

| Table | Key Fields | Notes |
|---|---|---|
| `users` | `name`, `phone`, `email`, `password_hash`, `role`, `is_active` | One account per user; role gates access |
| `driver_profiles` | `user_id`, `license_no`, `status`, `is_online`, `last_lat`, `last_lng` | Belongs to a user; admin-verified |
| `vehicles` | `owner_id`, `type` (bike/car/bus/truck/industrial), `plate_no`, `capacity`, `status` | Belongs to driver or owner |
| `documents` | `user_id`, `vehicle_id`, `doc_type`, `file_url`, `status` | Reviewed by admin |
| `rides` | `rider_id`, `driver_id`, `pickup`, `destination`, `fare`, `status` | Links rider ↔ driver |
| `ride_locations` | `ride_id`, `lat`, `lng`, `recorded_at` | Tracking snapshots per active ride |
| `rental_jobs` | `business_id`, `vehicle_type`, `route_or_site`, `start_date`, `details`, `status` | Posted by business |
| `quotes` | `job_id`, `owner_id`, `vehicle_id`, `price`, `status` | Many quotes per job |
| `bookings` | `job_id`, `quote_id`, `status`, `started_at`, `completed_at`, `delivery_proof` | Created on quote acceptance |
| `payments` | `booking_id` or `ride_id`, `amount`, `type`, `method`, `status`, `platform_fee`, `payout_amount` | Simulated gateway record |
| `ratings` | `from_user`, `to_user`, `ride_id` or `booking_id`, `score`, `comment` | Mutual post-completion ratings |
| `notifications` | `user_id`, `title`, `body`, `is_read` | Mirrors all push messages |

**Status progressions (forward-only):**
- Ride: `requested → accepted → in_progress → completed / cancelled`
- Booking: `pending → confirmed → in_progress → completed / cancelled`
- Payment: `pending → held → released / refunded / failed`
- Document: `pending → approved / rejected`

---

## 8. Payment Flow

Payments are **simulated**. The backend runs a fake gateway that mirrors a real provider's API so it can be swapped for SSLCommerz, aamarPay, bKash, or Nagad later without changing client code.

### 8.1 Ride Payment

```
Rider confirms ride complete
        │
        ▼
POST /payments/initiate  →  status: pending, returns fake checkout token
        │
        ▼
Rider taps "Pay" on checkout screen
        │
        ▼
POST /payments/{id}/confirm  →  status: held → released immediately
        │
        ▼
Platform fee deducted → payout_amount recorded for driver
```

### 8.2 Rental Advance & Balance

```
Business accepts quote
        │
        ▼
POST /payments/initiate (advance)  →  status: pending
        │
        ▼
Business taps "Pay Advance"
        │
        ▼
POST /payments/{id}/confirm  →  status: held
        │
        ▼
Owner starts job  →  advance released to owner (status: released)
        │
        ▼
Owner submits delivery proof → Business confirms
        │
        ▼
POST /payments/initiate (balance)  →  confirm  →  released
```

### 8.3 Cancellation

```
Booking cancelled before job starts
        │
        ▼
Held advance  →  status: refunded  →  returned to business
```

### 8.4 Commission

- Commission rate is a backend config setting (percentage TBD after pilot).
- On every `released` payment: `payout_amount = amount - platform_fee`.
- Both values are stored in the `payments` table.

### 8.5 Checkout UI

- Both web and Android show a styled checkout screen with **Pay** and **Fail** buttons.
- The screen is clearly labelled **"Simulated Payment — Not a real transaction."**
- Clients only call `initiate` and poll/read the status; they do not implement gateway logic.

---

## 9. Tech Stack & Constraints

### 9.1 Stack

| Layer | Technology | Hosting |
|---|---|---|
| **Backend** | Python – FastAPI (preferred), or Flask/Django | PythonAnywhere |
| **Database** | MySQL | PythonAnywhere |
| **Web** | Next.js (TypeScript) | Vercel |
| **Mobile** | Flet (Python) → `flet build apk` / `flet build aab` | Google Play (later) |
| **Maps** | flet-map (OpenStreetMap tiles) + flet-geolocator | Client side |
| **Push** | OneSignal via flet-onesignal | OneSignal |

### 9.2 Constraints

| Constraint | Impact | Mitigation |
|---|---|---|
| PythonAnywhere has no WebSocket support | No real-time push from server | Use polling (3–5 s) for live tracking |
| PythonAnywhere free plan restricts outbound requests | Backend cannot call OneSignal on free tier | Test push early; upgrade or move to Render/Railway/Fly.io |
| Android blocks cleartext HTTP | API must be HTTPS | PythonAnywhere provides HTTPS by default |
| Flet is early-stage | Fewer packages; desktop preview ≠ APK behaviour | Test every screen in a real APK build |
| Binary Python packages need Android wheels | Not all pip packages work in Flet APK | Vet all dependencies before the mobile phase |
| MySQL required | No PostgreSQL or SQLite | All schema and query design targets MySQL |

---

## 10. Out of Scope

The following are **explicitly excluded** from the lab version:

| Item | Reason |
|---|---|
| Real payment gateways (bKash, Nagad, SSLCommerz, aamarPay) | Requires business accounts and regulatory compliance |
| iOS app | Flet Android only for the lab; iOS if demand justifies post-lab |
| Insurance and financing partnerships | Business model item, not an MVP requirement |
| Recurring contracts and invoicing | Future enterprise feature |
| WebSocket-based real-time updates | Hosting constraint (PythonAnywhere) |
| Market sizing data | Marked "to be added" in the pitch |
| Multi-city support | Single city for the pilot |

---

## 11. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| PythonAnywhere ASGI/FastAPI incompatibility | Medium | High | Confirm ASGI support early; fall back to Flask (WSGI); ready to move to Render/Railway/Fly.io |
| Free-plan outbound request limits block OneSignal | Medium | Medium | Test push notifications against a real APK in Phase 1; upgrade or switch hosts if blocked |
| Backend phase runs over time | Medium | High | Strictly scope Phase 1; defer ratings polish and quote filtering before cutting core flows |
| Insufficient real users for demo matching | High | Medium | Seed test drivers and vehicles in DB; recruit lab volunteers early |
| API changes break web or mobile | Low | High | Version the API (`/api/v1/`); generate typed clients from the OpenAPI spec |
| Flet APK incompatibility with binary packages | Medium | Medium | Audit all dependencies before the mobile phase; replace with pure-Python alternatives where needed |
| Simulated payment mistaken for real transaction | Low | Low | Label checkout screen clearly; note in demo script |

---

## 12. Roadmap & Milestones

Development is **strictly sequential** and **gate-driven**: a phase does not begin until the previous gate is passed. No bug that blocks a core flow carries forward.

### Phase 1 — Backend (Priority: Highest)

| Milestone | Deliverable |
|---|---|
| M1.1 | Project setup: FastAPI app, MySQL connection, migrations, folder structure |
| M1.2 | Auth: register, login, refresh tokens, role middleware |
| M1.3 | Profile, documents upload, admin verification endpoints |
| M1.4 | Vehicles CRUD |
| M1.5 | Ride flow: request, accept, location, complete |
| M1.6 | Rental flow: job post, quote, accept quote, booking lifecycle |
| M1.7 | Simulated payment endpoints |
| M1.8 | Ratings and notifications |
| M1.9 | Automated tests (pytest) for all core flows |
| **Gate 1** | ✅ Full ride + full rental tested end-to-end via Swagger/pytest against MySQL |

### Phase 2 — Web App (Next.js)

| Milestone | Deliverable |
|---|---|
| M2.1 | Generate typed API client from OpenAPI spec |
| M2.2 | Login, token handling (httpOnly cookies), role-based routing |
| M2.3 | Admin panel: verification queue, booking list, dispute view, reports |
| M2.4 | Business dashboard: post job, compare quotes, pay advance, confirm delivery, view invoices |
| M2.5 | Simulated checkout page |
| M2.6 | Deploy to Vercel; add domain to API CORS list |
| **Gate 2** | ✅ Full rental job runs from web UI with no manual database edits |

### Phase 3 — Mobile App (Flet / Android)

| Milestone | Deliverable |
|---|---|
| M3.1 | Project setup, API client, secure token storage |
| M3.2 | Login and role-based screens (rider, driver, owner) |
| M3.3 | Ride flow: request, driver match, live tracking (polling), rating |
| M3.4 | Rental flow: job list, quotes, booking status, delivery confirmation |
| M3.5 | Simulated checkout screen |
| M3.6 | Push notifications via OneSignal; test on real Android device |
| M3.7 | Release build (`flet build aab`) |
| **Gate 3** | ✅ Full ride + full rental complete on a real Android phone against the deployed API |

### Post-Lab (Future)

- Real payment gateway integration
- iOS app
- Multi-city rollout
- Recurring contracts, subscriptions, insurance partnerships

---

*This PRD is derived from the MiMu project document authored by MD Habibullah Mahmud, November 2026.*
