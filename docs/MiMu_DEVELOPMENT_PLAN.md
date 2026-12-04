# MiMu — Comprehensive Development Plan

> **Project:** MiMu – Smart Transportation Solution  
> **Author:** MD Habibullah Mahmud (Habib), CSE, NITER  
> **Date:** November 2026  
> **Version:** 1.0  
> **Execution Order:** **Phase 1: Backend** ➔ **Phase 2: Mobile App (Flet/Android)** ➔ **Phase 3: Web App (Next.js)**  
> **Companion Documents:** [MiMu_PRD.md](file:///home/xenon/Documents/GitHub/MiMu%20-%20Smart%20Transportation%20Solution/docs/MiMu_PRD.md) · [MiMu_TRD.md](file:///home/xenon/Documents/GitHub/MiMu%20-%20Smart%20Transportation%20Solution/docs/MiMu_TRD.md) · [MiMu_ERD.md](file:///home/xenon/Documents/GitHub/MiMu%20-%20Smart%20Transportation%20Solution/docs/MiMu_ERD.md) · [MiMu_DESIGN.md](file:///home/xenon/Documents/GitHub/MiMu%20-%20Smart%20Transportation%20Solution/docs/MiMu_DESIGN.md)

---

## Table of Contents

1. [Executive Summary & Order of Operations](#1-executive-summary--order-of-operations)
2. [Phase 1: Backend Development (FastAPI + MySQL)](#2-phase-1-backend-development-fastapi--mysql)
   - [Sprint 1.1: Core Scaffolding, DB & Migrations](#sprint-11-core-scaffolding-db--migrations)
   - [Sprint 1.2: Authentication, RBAC & Profile Management](#sprint-12-authentication-rbac--profile-management)
   - [Sprint 1.3: Document Storage & Admin Verification](#sprint-13-document-storage--admin-verification)
   - [Sprint 1.4: Vehicles & Driver Online Management](#sprint-14-vehicles--driver-online-management)
   - [Sprint 1.5: Ride Flow & Polling-Based Location Tracking](#sprint-15-ride-flow--polling-based-location-tracking)
   - [Sprint 1.6: Rental Flow (Jobs, Quotes, Bookings)](#sprint-16-rental-flow-jobs-quotes-bookings)
   - [Sprint 1.7: Simulated Payment Engine & Commission](#sprint-17-simulated-payment-engine--commission)
   - [Sprint 1.8: Ratings, In-App Notifications & OneSignal Push](#sprint-18-ratings-in-app-notifications--onesignal-push)
   - [Sprint 1.9: Admin Operations, Analytics & Seed Scripts](#sprint-19-admin-operations-analytics--seed-scripts)
   - [Phase 1 Quality Gate & Verification Checklist](#phase-1-quality-gate--verification-checklist)
3. [Phase 2: Mobile App Development (Flet / Android)](#3-phase-2-mobile-app-development-flet--android)
   - [Sprint 2.1: Project Setup, Design System & API Client](#sprint-21-project-setup-design-system--api-client)
   - [Sprint 2.2: Auth, Role Routing & Document Upload](#sprint-22-auth-role-routing--document-upload)
   - [Sprint 2.3: Rider Flow (Map, Request, Live Tracking & Rating)](#sprint-23-rider-flow-map-request-live-tracking--rating)
   - [Sprint 2.4: Driver Flow (Toggle Online, Incoming Alert, Location Loop)](#sprint-24-driver-flow-toggle-online-incoming-alert-location-loop)
   - [Sprint 2.5: Vehicle Owner Flow (Rental Jobs, Quotes, Delivery Proof)](#sprint-25-vehicle-owner-flow-rental-jobs-quotes-delivery-proof)
   - [Sprint 2.6: Simulated Payment Checkout Screen](#sprint-26-simulated-payment-checkout-screen)
   - [Sprint 2.7: Push Notifications (OneSignal) & In-App Bell](#sprint-27-push-notifications-onesignal--in-app-bell)
   - [Sprint 2.8: Android Build, Packaging & Real-Device Testing](#sprint-28-android-build-packaging--real-device-testing)
   - [Phase 2 Quality Gate & Verification Checklist](#phase-2-quality-gate--verification-checklist)
4. [Phase 3: Web App Development (Next.js)](#4-phase-3-web-app-development-nextjs)
   - [Sprint 3.1: Next.js Scaffolding, Tailwind Tokens & API Client Gen](#sprint-31-nextjs-scaffolding-tailwind-tokens--api-client-gen)
   - [Sprint 3.2: Auth Handling (httpOnly Cookies) & Route Middleware](#sprint-32-auth-handling-httponly-cookies--route-middleware)
   - [Sprint 3.3: Business Portal (Job Posting, Quotes, Advance Checkout)](#sprint-33-business-portal-job-posting-quotes-advance-checkout)
   - [Sprint 3.4: Business Delivery Confirmation & Invoicing](#sprint-34-business-delivery-confirmation--invoicing)
   - [Sprint 3.5: Admin Panel (Verification Queue & Document Review)](#sprint-35-admin-panel-verification-queue--document-review)
   - [Sprint 3.6: Admin Panel (Live Bookings, Disputes & Reports)](#sprint-36-admin-panel-live-bookings-disputes--reports)
   - [Sprint 3.7: Landing Page & Vercel Production Deployment](#sprint-37-landing-page--vercel-production-deployment)
   - [Phase 3 Quality Gate & Verification Checklist](#phase-3-quality-gate--verification-checklist)
5. [Cross-Cutting Concerns & Operational Runbook](#5-cross-cutting-concerns--operational-runbook)
6. [Traceability Matrix & Deliverable Map](#6-traceability-matrix--deliverable-map)

---

## 1. Executive Summary & Order of Operations

MiMu delivers a unified platform for everyday rides (bike/car) and heavy vehicle rentals (bus/truck/industrial). To eliminate cross-team blockers and respect strict environmental constraints, the implementation strictly proceeds in three sequential, gated phases:

```
┌────────────────────────────────────────────────────────┐
│ Phase 1: Backend (FastAPI + MySQL)                     │
│ Complete API, business logic, DB, tests & OpenAPI spec │
└───────────────────────────┬────────────────────────────┘
                            │  GATE 1: All pytest tests pass;
                            │          OpenAPI spec frozen;
                            │          Deployed to cloud HTTPS
                            ▼
┌────────────────────────────────────────────────────────┐
│ Phase 2: Mobile App (Flet / Android)                   │
│ Rider, Driver & Vehicle Owner screens + APK builds     │
└───────────────────────────┬────────────────────────────┘
                            │  GATE 2: Full ride & rental flows
                            │          verified on real Android phone
                            │          against live backend
                            ▼
┌────────────────────────────────────────────────────────┐
│ Phase 3: Web App (Next.js 14+)                         │
│ Business Dashboard & Admin Oversight Panel             │
└────────────────────────────────────────────────────────┘
                            GATE 3: End-to-end rental & admin
                                    verification deployed to Vercel
```

---

## 2. Phase 1: Backend Development (FastAPI + MySQL)

### Sprint 1.1: Core Scaffolding, DB & Migrations
- **Tasks:**
  - [ ] Initialize Python virtual environment with dependencies (`fastapi`, `uvicorn`, `sqlalchemy>=2.0`, `pymysql`, `alembic`, `pydantic-settings`, `pytest`).
  - [ ] Configure `app/config.py` using `pydantic-settings` to load `.env` (DB URL, JWT secret, CORS).
  - [ ] Implement `app/database.py` with SQLAlchemy engine, `sessionmaker`, and declarative `Base`.
  - [ ] Setup Alembic (`alembic init migrations`) configured for MySQL async/sync engine.
  - [ ] Create initial Alembic migration creating the 12 schema tables matching `MiMu_ERD.md`.
  - [ ] Implement global CORS middleware and standardized JSON error handler (`app/core/exceptions.py`).
- **Acceptance Criteria:**
  - Running `alembic upgrade head` creates all 12 tables in MySQL with correct keys, datatypes, and constraints.
  - Health check endpoint `GET /api/v1/health` returns `{"status": "healthy", "database": "connected"}`.

### Sprint 1.2: Authentication, RBAC & Profile Management
- **Tasks:**
  - [ ] Implement password hashing and verification using `passlib[bcrypt]` in `app/core/security.py`.
  - [ ] Implement JWT access and refresh token generation with HMAC-SHA256 (`python-jose`).
  - [ ] Build endpoints in `app/routers/auth.py`:
    - `POST /api/v1/auth/register` (creates user with selected role).
    - `POST /api/v1/auth/login` (validates credentials, returns access & refresh tokens).
    - `POST /api/v1/auth/refresh` (issues new access token).
  - [ ] Create dependency injection guards in `app/core/dependencies.py`:
    - `get_current_user`: extracts & decodes Bearer token.
    - `require_role(*roles)`: enforces role authorization or raises HTTP 403.
  - [ ] Build profile endpoints `GET /api/v1/me` and `PUT /api/v1/me`.
- **Acceptance Criteria:**
  - Users can register with distinct roles (`rider`, `driver`, `owner`, `business`, `admin`).
  - Access tokens expire in 30 minutes; refresh tokens expire in 7 days.
  - Endpoints protected with `require_role("driver")` reject riders with HTTP 403.

### Sprint 1.3: Document Storage & Admin Verification
- **Tasks:**
  - [ ] Setup file upload directory `UPLOAD_DIR` outside web root with path sanitization (`app/utils/file_utils.py`).
  - [ ] Build upload endpoint `POST /api/v1/me/documents` accepting `multipart/form-data` (PDF, JPEG, PNG <= 10MB).
  - [ ] Store document record in `documents` table with initial status `pending`.
  - [ ] Build secure streaming endpoint `GET /api/v1/me/documents/{id}/file` verifying user ownership or admin role.
  - [ ] Build admin verification endpoints in `app/routers/admin.py`:
    - `GET /api/v1/admin/verifications` (filter by `pending`, `approved`, `rejected`).
    - `POST /api/v1/admin/verifications/{id}/approve` (updates document and user/vehicle status to `approved`).
    - `POST /api/v1/admin/verifications/{id}/reject` (stores `reject_reason`).
- **Acceptance Criteria:**
  - Unauthenticated requests to read documents return HTTP 401. Non-admin users cannot read others' documents (HTTP 403).
  - Approving a driver's license automatically flags their `driver_profiles.status = 'approved'`.

### Sprint 1.4: Vehicles & Driver Online Management
- **Tasks:**
  - [ ] Build `app/routers/vehicles.py`:
    - `POST /api/v1/vehicles` (add vehicle: type, plate, capacity).
    - `GET /api/v1/vehicles` (list vehicles owned by calling user).
    - `PUT /api/v1/vehicles/{id}` (update details).
  - [ ] Build driver status endpoints in `app/routers/profile.py`:
    - `POST /api/v1/driver/toggle-online` (checks `driver_profiles.status == 'approved'`; toggles `is_online`).
    - `POST /api/v1/driver/location` (updates `last_lat`, `last_lng`).
- **Acceptance Criteria:**
  - Drivers with `pending` or `rejected` profiles are forbidden from toggling online (HTTP 400).
  - Only approved vehicles can be activated for rides.

### Sprint 1.5: Ride Flow & Polling-Based Location Tracking
- **Tasks:**
  - [ ] Implement Haversine distance calculator in `app/utils/geo.py`.
  - [ ] Build driver matching service `app/services/matching_service.py` to find nearest approved, online driver.
  - [ ] Build ride endpoints in `app/routers/rides.py`:
    - `POST /api/v1/rides` (Rider creates request; finds candidate driver).
    - `POST /api/v1/rides/{id}/accept` (Driver accepts ride; status `accepted`).
    - `POST /api/v1/rides/{id}/location` (Driver posts GPS update; inserts into `ride_locations` & updates profile).
    - `GET /api/v1/rides/{id}` (Rider polls status and latest driver coordinates).
    - `POST /api/v1/rides/{id}/complete` (Driver completes ride; calculates fare).
    - `POST /api/v1/rides/{id}/cancel` (Allows cancellation prior to pickup).
- **Acceptance Criteria:**
  - Location breadcrumbs accumulate in `ride_locations` with timestamps.
  - Ride status moves forward only: `requested -> accepted -> in_progress -> completed`.

### Sprint 1.6: Rental Flow (Jobs, Quotes, Bookings)
- **Tasks:**
  - [ ] Build rental job endpoints in `app/routers/jobs.py`:
    - `POST /api/v1/jobs` (Business creates job: vehicle type, route/site, start date, cargo).
    - `GET /api/v1/jobs` (Filter open jobs by vehicle type; accessible by verified owners).
    - `GET /api/v1/jobs/{id}` (Job details + quote count).
  - [ ] Build quotes endpoints in `app/routers/quotes.py`:
    - `POST /api/v1/jobs/{id}/quotes` (Owner submits quote with price & approved vehicle).
    - `POST /api/v1/quotes/{id}/accept` (Business accepts quote; triggers booking creation; rejects competing quotes).
  - [ ] Build booking lifecycle endpoints in `app/routers/bookings.py`:
    - `GET /api/v1/bookings` (List user bookings).
    - `POST /api/v1/bookings/{id}/start` (Owner starts job; advance released).
    - `POST /api/v1/bookings/{id}/deliver` (Owner uploads delivery proof photo/code).
    - `POST /api/v1/bookings/{id}/confirm` (Business confirms delivery; unlocks final balance).
- **Acceptance Criteria:**
  - Accepting one quote atomically sets all other quotes for that job to `declined` in a single DB transaction.
  - A booking record is created atomically with `status = 'pending'`.

### Sprint 1.7: Simulated Payment Engine & Commission
- **Tasks:**
  - [ ] Implement payment service in `app/services/payment_service.py` with transactional isolation.
  - [ ] Build payment endpoints in `app/routers/payments.py`:
    - `POST /api/v1/payments/initiate` (Generates checkout token; status `pending`).
    - `POST /api/v1/payments/{id}/confirm` (Transitions status to `held` or `released`).
    - `POST /api/v1/payments/{id}/fail` (Simulates gateway failure; status `failed`).
  - [ ] Implement commission deduction calculation:
    $$\text{Platform Fee} = \text{Amount} \times \text{COMMISSION\_RATE}$$
    $$\text{Payout Amount} = \text{Amount} - \text{Platform Fee}$$
  - [ ] Wire booking advance holding: advance is `held` upon quote acceptance, and `released` when owner calls `/bookings/{id}/start`.
  - [ ] Implement cancellation refund: moving `held` payment to `refunded`.
- **Acceptance Criteria:**
  - State machine transitions enforce: `pending -> held -> released/refunded/failed`.
  - Money calculations use `Decimal(12,2)` with zero floating-point precision loss.

### Sprint 1.8: Ratings, In-App Notifications & OneSignal Push
- **Tasks:**
  - [ ] Build ratings endpoints in `app/routers/ratings.py`:
    - `POST /api/v1/ratings` (Score 1–5 + comment for completed ride or booking).
  - [ ] Build in-app notifications in `app/routers/notifications.py`:
    - `GET /api/v1/notifications` (List notifications for current user with unread count).
    - `PUT /api/v1/notifications/{id}/read` (Mark notification as read).
  - [ ] Implement notification dispatcher in `app/services/notification_service.py`:
    - Writes to MySQL `notifications` table.
    - Sends outbound asynchronous HTTP request to OneSignal REST API via `httpx`.
- **Acceptance Criteria:**
  - Rating can only be submitted for completed rides/bookings by actual participants.
  - Outbound push failure gracefully logs error without rolling back DB transaction.

### Sprint 1.9: Admin Operations, Analytics & Seed Scripts
- **Tasks:**
  - [ ] Build admin oversight endpoints in `app/routers/admin.py`:
    - `GET /api/v1/admin/bookings` (Audit trail of all system rides & rental bookings).
    - `GET /api/v1/admin/reports` (Aggregated statistics: total rides, revenue, active drivers).
  - [ ] Create DB seeding script `backend/scripts/seed_demo.py`:
    - Creates 1 admin, 5 riders, 5 drivers (with vehicles & licenses), 3 owners, 2 businesses, and sample jobs.
- **Acceptance Criteria:**
  - Running `python backend/scripts/seed_demo.py` populates a clean database ready for end-to-end testing.

### Phase 1 Quality Gate & Verification Checklist
- [ ] 100% of core flow tests pass via `pytest tests/` (`test_auth.py`, `test_rides.py`, `test_rental.py`, `test_payments.py`).
- [ ] OpenAPI specification exported and verified at `http://<host>/openapi.json`.
- [ ] Backend deployed and verified reachable over HTTPS (e.g., PythonAnywhere or Render).

---

## 3. Phase 2: Mobile App Development (Flet / Android)

### Sprint 2.1: Project Setup, Design System & API Client
- **Tasks:**
  - [ ] Setup `mobile-app/` directory with Flet configuration and dependencies (`httpx`, `flet-map`, `flet-geolocator`).
  - [ ] Implement design tokens in `mobile-app/theme.py` matching [MiMu_DESIGN.md](file:///home/xenon/Documents/GitHub/MiMu%20-%20Smart%20Transportation%20Solution/docs/MiMu_DESIGN.md) (Brand Teal `#0D9E8A`, Amber `#F59E0B`, rounded-full buttons, typography).
  - [ ] Build async API client wrapper in `mobile-app/api/client.py`:
    - Injects Bearer token from local storage.
    - Handles automatic 401 token refresh and request retry.
  - [ ] Create base layout shell with header, bottom navigation bar, and offline banner.
- **Acceptance Criteria:**
  - App launches cleanly on desktop (`flet run mobile-app/main.py`) with theme colors and responsive layout.

### Sprint 2.2: Auth, Role Routing & Document Upload
- **Tasks:**
  - [ ] Build `screens/login.py` (Email/phone + password).
  - [ ] Build `screens/register.py` (Name, phone, email, password, role picker: Rider, Driver, Owner).
  - [ ] Implement role-based router redirecting user to Rider, Driver, or Owner home.
  - [ ] Build document upload screen `screens/documents.py`:
    - Image/file picker for NID and Driving License.
    - Status badge displaying `Pending Approval`, `Approved`, or `Rejected` with reason.
- **Acceptance Criteria:**
  - JWT tokens securely saved to device client storage.
  - Unapproved drivers are prevented from opening the driving screen.

### Sprint 2.3: Rider Flow (Map, Request, Live Tracking & Rating)
- **Tasks:**
  - [ ] Build `screens/rider/home.py` using `flet-map` with OpenStreetMap tiles.
  - [ ] Implement pickup and destination input with bottom sheet modal (`ride-request-sheet`).
  - [ ] Build ride searching and match screen showing selected driver and vehicle details.
  - [ ] Implement live tracking view `screens/rider/tracking.py`:
    - Polls `GET /api/v1/rides/{id}` every 3–5 seconds.
    - Updates driver car/bike icon marker on `flet-map`.
  - [ ] Build post-ride completion screen showing fare, checkout button, and star rating modal (1–5 stars).
- **Acceptance Criteria:**
  - Rider sees driver marker move smoothly across map updates during polling.
  - Completing rating returns rider to clean home state.

### Sprint 2.4: Driver Flow (Toggle Online, Incoming Alert, Location Loop)
- **Tasks:**
  - [ ] Build `screens/driver/home.py`:
    - Prominent online/offline switch (`is_online`).
    - Vehicle selection dropdown.
  - [ ] Implement incoming ride request popup with 30-second countdown timer and pickup address.
  - [ ] Build active ride screen `screens/driver/active_ride.py`:
    - Starts background polling loop every 4s using `flet-geolocator` to call `POST /api/v1/rides/{id}/location`.
    - "Complete Ride" button initiating fare settlement.
- **Acceptance Criteria:**
  - Background GPS loop starts on ride accept and terminates reliably on ride complete.

### Sprint 2.5: Vehicle Owner Flow (Rental Jobs, Quotes, Delivery Proof)
- **Tasks:**
  - [ ] Build open jobs board `screens/owner/job_list.py`:
    - List of available jobs filtered by owner vehicle types (Bus, Truck, Industrial).
  - [ ] Build quote submission sheet `screens/owner/quote_form.py` (Price, vehicle selection).
  - [ ] Build confirmed booking tracker `screens/owner/booking_detail.py`:
    - "Start Job" button (triggers advance release).
    - "Submit Delivery Proof" screen (camera photo capture or code entry).
- **Acceptance Criteria:**
  - Owner can quote on multiple jobs, view winning bids, and upload delivery photo.

### Sprint 2.6: Simulated Payment Checkout Screen
- **Tasks:**
  - [ ] Build checkout screen `screens/checkout.py` matching [MiMu_DESIGN.md](file:///home/xenon/Documents/GitHub/MiMu%20-%20Smart%20Transportation%20Solution/docs/MiMu_DESIGN.md):
    - Clearly labeled banner: *"Simulated Payment — Not a real transaction"*.
    - Prominent amount in `{typography.heading-lg}`.
    - Two action pills: **"Pay Now (Success)"** and **"Simulate Failure"**.
  - [ ] Wire callbacks to `/api/v1/payments/{id}/confirm` and `/api/v1/payments/{id}/fail`.
- **Acceptance Criteria:**
  - Successful checkout updates the underlying ride/booking status and transitions back to dashboard.

### Sprint 2.7: Push Notifications (OneSignal) & In-App Bell
- **Tasks:**
  - [ ] Integrate `flet-onesignal` with OneSignal App ID.
  - [ ] Register device push token with backend upon user login.
  - [ ] Build notification tray `screens/notifications.py` showing recent ride/quote alerts.
- **Acceptance Criteria:**
  - Push message appears in Android notification shade when ride is accepted or quote received.

### Sprint 2.8: Android Build, Packaging & Real-Device Testing
- **Tasks:**
  - [ ] Configure `pubspec.yaml` and Android permissions (`INTERNET`, `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION`).
  - [ ] Build debug APK using `flet build apk`.
  - [ ] Test on real Android smartphone connected via USB/ADB against deployed HTTPS backend.
- **Acceptance Criteria:**
  - APK installs and runs without crashes on Android 8.0+ physical devices.

### Phase 2 Quality Gate & Verification Checklist
- [ ] Complete end-to-end ride completed between two physical phones (Rider phone + Driver phone).
- [ ] Complete rental job quoted and delivered by Vehicle Owner via APK.
- [ ] GPS polling verified without ANR (Application Not Responding) or memory leaks.

---

## 4. Phase 3: Web App Development (Next.js)

### Sprint 3.1: Next.js Scaffolding, Tailwind Tokens & API Client Gen
- **Tasks:**
  - [ ] Initialize Next.js 14+ project in `web/` with TypeScript, App Router, and Tailwind CSS.
  - [ ] Configure `tailwind.config.js` with MiMu design system tokens from [MiMu_DESIGN.md](file:///home/xenon/Documents/GitHub/MiMu%20-%20Smart%20Transportation%20Solution/docs/MiMu_DESIGN.md) (`brand-teal`, `brand-amber`, `ink`, `rounded-full`).
  - [ ] Run OpenAPI client generator (`npx openapi-typescript-codegen`) targeting backend `openapi.json` into `web/lib/api`.
  - [ ] Setup TanStack Query (`@tanstack/react-query`) for cached server state.
- **Acceptance Criteria:**
  - Generated TypeScript client compiles without type errors.

### Sprint 3.2: Auth Handling (httpOnly Cookies) & Route Middleware
- **Tasks:**
  - [ ] Implement Next.js Route Handlers (`app/api/auth/login/route.ts`, `logout/route.ts`):
    - Stores access/refresh tokens in `httpOnly`, `Secure`, `SameSite=Strict` cookies.
  - [ ] Implement Next.js edge middleware (`middleware.ts`):
    - Inspects JWT role; redirects unauthenticated users to `/login`.
    - Protects `/admin/*` (admin role only) and `/business/*` (business role only).
- **Acceptance Criteria:**
  - Tokens are completely inaccessible to client-side JavaScript, preventing XSS token theft.

### Sprint 3.3: Business Portal (Job Posting, Quotes, Advance Checkout)
- **Tasks:**
  - [ ] Build job creation page `app/business/jobs/new/page.tsx` (Vehicle type, site/route, cargo description, date).
  - [ ] Build job overview & quote comparison page `app/business/jobs/[id]/page.tsx`:
    - Side-by-side quote comparison table showing price, owner rating, and vehicle details.
  - [ ] Build web checkout page `app/business/checkout/[id]/page.tsx` for advance payment.
- **Acceptance Criteria:**
  - Business user can post a job, view incoming quotes in real-time, and accept the winning quote.

### Sprint 3.4: Business Delivery Confirmation & Invoicing
- **Tasks:**
  - [ ] Build booking tracking view `app/business/bookings/[id]/page.tsx`:
    - Shows job status (`in_progress`, `awaiting_confirmation`).
    - Displays uploaded delivery photo proof.
    - "Confirm Delivery & Release Balance" button.
  - [ ] Build downloadable printable invoice summary component.
- **Acceptance Criteria:**
  - Confirming delivery initiates balance payment and concludes booking.

### Sprint 3.5: Admin Panel (Verification Queue & Document Review)
- **Tasks:**
  - [ ] Build admin verification layout `app/admin/verifications/page.tsx`:
    - Tabbed view: `Pending (count)`, `Approved`, `Rejected`.
    - Modal document viewer with full-resolution image/PDF inspection.
    - Quick actions: "Approve" (Teal) and "Reject with Reason" (Coral).
- **Acceptance Criteria:**
  - Admin approval instantly enables the driver/vehicle in the database without manual DB edits.

### Sprint 3.6: Admin Panel (Live Bookings, Disputes & Reports)
- **Tasks:**
  - [ ] Build global booking monitor `app/admin/bookings/page.tsx`:
    - Filterable table of all rides and rentals with status badges.
  - [ ] Build platform analytics dashboard `app/admin/reports/page.tsx`:
    - KPI cards: Total Completed Rides, Active Rental Jobs, Platform Fees Collected (10%), Average Ratings.
- **Acceptance Criteria:**
  - Metrics accurately reflect real records in MySQL database.

### Sprint 3.7: Landing Page & Vercel Production Deployment
- **Tasks:**
  - [ ] Build public landing page `app/page.tsx` with hero display, service cards (Ride & Rental), stats strip, and footer.
  - [ ] Configure Vercel production deployment linked to GitHub repository.
  - [ ] Add Vercel production domain to backend `CORS_ORIGINS`.
- **Acceptance Criteria:**
  - Web application is live and operational on Vercel with zero console errors.

### Phase 3 Quality Gate & Verification Checklist
- [ ] End-to-end rental flow tested: Business posts job on Web ➔ Owner quotes & delivers on Mobile ➔ Business confirms on Web.
- [ ] Admin document verification executed completely via Web Admin Panel.

---

## 5. Cross-Cutting Concerns & Operational Runbook

### 5.1 Environment Configuration Matrix

| Variable | Backend (`.env`) | Mobile App (`config.py`) | Web App (`.env.local`) |
|---|---|---|---|
| `API_BASE_URL` | N/A | `https://api.yourdomain.com` | `https://api.yourdomain.com` |
| `DATABASE_URL` | `mysql+pymysql://...` | N/A | N/A |
| `SECRET_KEY` | 256-bit random string | N/A | N/A (uses backend) |
| `ONESIGNAL_APP_ID` | UUID string | UUID string | N/A |
| `COMMISSION_RATE` | `0.10` (10%) | N/A | N/A |

### 5.2 Error Handling & Resilience
- **Database Failures:** DB operations for status updates, payments, and quotes use `with db.begin():` transactions. If any step fails, the entire transaction rolls back cleanly.
- **Mobile Network Drops:** The mobile API client implements an exponential backoff retry loop (1s, 2s, 4s) for network timeouts.
- **Polling Throttling:** Polling loops pause automatically when the app is minimized or backgrounded to conserve battery and server bandwidth.

---

## 6. Traceability Matrix & Deliverable Map

| PRD / Functional Req | TRD Section | Implementation Sprint | Deliverable Artifact |
|---|---|---|---|
| FR-A1 to FR-A3 (Auth) | TRD §4.3, §5.1 | Sprint 1.2, 2.2, 3.2 | `app/routers/auth.py`, JWT middleware |
| FR-A4 to FR-A7 (Verification) | TRD §8.1, §8.2 | Sprint 1.3, 2.2, 3.5 | Document upload & Admin review queue |
| FR-R1 to FR-R8 (Ride Flow) | TRD §2.6, §4.4, §6.2 | Sprint 1.5, 2.3, 2.4 | Haversine matching, Map tracking |
| FR-J1 to FR-J9 (Rental Flow) | TRD §4.5, §4.6 | Sprint 1.6, 2.5, 3.3 | Job board, Quote comparator, Proof upload |
| Payment Simulation & Fee | TRD §7.1, §7.2 | Sprint 1.7, 2.6, 3.3 | Transactional state engine, Checkout UI |
| Ratings & Notifications | TRD §9.1, §9.3 | Sprint 1.8, 2.7 | OneSignal dispatch, In-app notification bell |
| Admin Oversight & Reports | TRD §4.7 | Sprint 1.9, 3.6 | Admin booking audit & KPI reports |

---

*This comprehensive development plan represents the authoritative implementation roadmap for the MiMu platform. Authored by MD Habibullah Mahmud, November 2026.*
