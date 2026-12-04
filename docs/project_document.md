# MiMu Project Document

Nov 17, 2026 · @hsbib

## 1. Overview

MiMu is one app for everyday rides and heavy-vehicle rentals: riders book a bike or car in minutes, and businesses post jobs for buses, trucks and industrial vehicles and receive quotes from verified owners. MiMu handles matching, booking, payment, live tracking and ratings.

This document describes the build of MiMu as an academic lab project by MD Habibullah Mahmud (Habib), CSE, NITER. It is built as one Python REST API serving a Next.js web app and a Flet (Python) Android app, with simulated payments. The target is roughly 150 to 200 users in one city.

## 2. Problem Statement and Objectives

Transport customers and vehicle owners lack a trusted, digital way to find each other. The pitch names four gaps:

- **No visibility:** customers cannot compare prices, availability or vehicle condition.
- **No trust layer:** documents, drivers and cargo handling are rarely verified.
- **Idle capacity:** owners with spare vehicles have no steady way to find jobs.
- **Paper-based payments:** advances, balances and receipts are handled in cash or by hand.

**Objectives**

1. Deliver a working ride flow (bike and car) from request to rating.
2. Deliver a working rental flow (bus, truck, industrial) from job post to proof of delivery.
3. Verify drivers, owners and their documents through an admin panel.
4. Demonstrate payments, advance holding and commission through a simulated gateway.

## 3. Scope and Assumptions

The project covers one city in Bangladesh and about 150 to 200 users, with rides and rentals built in parallel.

**In scope**

- Bike and car ride requests, matching, tracking, ratings.
- Rental job posts, owner quotes, booking, proof of delivery.
- Simulated payments with advance holding and commission.
- Admin panel for verification and booking oversight.
- Android app (Flet) and web app (Next.js).

**Out of scope for the lab version**

- Real payment gateways (bKash, Nagad, SSLCommerz).
- iOS app, insurance and financing partnerships, recurring contracts.
- Market sizing (marked "to be added" in the pitch).

**Assumptions**

- MySQL is the required database.
- The backend must be ready before web and mobile work begins.
- Live tracking uses polling, not WebSockets, to fit the hosting.

## 4. Users and Roles

Five roles share one account system; the role decides which screens and endpoints a user can reach.

| Role | Who | Main actions |
| --- | --- | --- |
| Rider | Commuter | Request bike or car ride, track, pay, rate |
| Driver | Bike or car driver | Upload documents, go online, accept rides, earn payouts |
| Vehicle owner | Bus, truck or industrial vehicle owner or fleet | List vehicles, send quotes, run jobs, earn payouts |
| Business | Factory, builder, trader | Post rental jobs, accept quotes, pay advance, confirm delivery |
| Admin | MiMu staff | Verify documents, manage bookings, handle disputes |

## 5. Functional Requirements

**Accounts and verification**

- Register and log in with role selection; refresh tokens keep sessions alive.
- Drivers and owners upload vehicle and identity documents; an admin approves or rejects them.

**Ride flow (bike and car)**

1. Rider requests a ride with pickup and destination.
2. System finds nearby online, verified drivers by distance.
3. A driver accepts; the rider sees the driver and vehicle.
4. Driver location updates every 3 to 5 seconds while the ride is active.
5. Ride completes, fare is paid, both sides rate each other.

**Rental flow (bus, truck, industrial)**

1. Business posts a job: vehicle type, route or site, date, cargo or purpose.
2. Verified owners send quotes.
3. Business accepts one quote and pays the advance, which is held.
4. Job starts and the advance is released; the owner updates status.
5. Delivery is confirmed with proof (photo or code), balance is paid, ratings follow.

**Other**

- Notifications for matches, quotes, status changes and payments.
- Ratings and reviews for drivers, owners and customers.
- Admin panel: verification queue, booking list, dispute handling, basic reports.

## 6. Non-Functional Requirements

| Area | Requirement |
| --- | --- |
| Performance | Typical API responses under 1 second at 200 users; location polling every 3 to 5 seconds |
| Security | HTTPS only, hashed passwords, JWT with short-lived access tokens, role checks on every endpoint |
| Reliability | Payment and booking state changes are transactional; no state change is lost on error |
| Usability | Role-based screens, simple booking in a few taps, clear status labels |
| Compatibility | Android 8 and above; current Chrome, Edge and Safari for web |
| Maintainability | Versioned API (`/api/v1/`), migrations for every schema change, automated tests for core flows |

## 7. System Architecture

&#91;embedded content: architecture · 2 clients, 1 API, 3 services\]

Both clients talk only to the REST API. All business rules, payment states and permissions live in the backend, so the web and Android apps stay thin and can be built one after the other.

## 8. Technology Stack and Hosting

| Layer | Choice | Hosting | Notes |
| --- | --- | --- | --- |
| Backend | Python REST API (FastAPI recommended) | PythonAnywhere | Check PythonAnywhere's ASGI status for FastAPI; Flask or Django also fit its WSGI hosting |
| Database | MySQL | PythonAnywhere | Required by the project |
| Web | Next.js | Vercel | Admin panel and business dashboard; API URL in an environment variable |
| Mobile | Flet (Python), Android only | Google Play (later) | Build with flet build apk, publish with flet build aab |
| Push | OneSignal (flet-onesignal) | OneSignal | Ride, quote and payment notifications |
| Maps | flet-map (OpenStreetMap-style tiles) | Client side | Pickup, destination, live driver position; GPS through flet-geolocator |

**Hosting limits to plan around**

- PythonAnywhere has no real WebSocket support, so live tracking uses polling.
- The free plan restricts outbound requests to an allowlist; Calls from the backend to the push service may need a paid plan or another host.
- Android blocks cleartext HTTP, so the API must be served over HTTPS.
- If the lab demo needs real-time updates, Render, Railway or Fly.io can host the same API without code changes.

## 9. Database Design (MySQL)

Twelve core tables cover the pitch. Every table has `id`, `created_at` and `updated_at`; money columns use `DECIMAL(12,2)` and coordinates use `DECIMAL(9,6)`.

| Table | Key fields | Relationships |
| --- | --- | --- |
| users | name, phone, email, password\_hash, role, is\_active | One user per account; role decides access |
| driver\_profiles | user\_id, license\_no, status, is\_online, last\_lat, last\_lng | Belongs to a user; verified by an admin |
| vehicles | owner\_id, type (bike, car, bus, truck, industrial), plate\_no, capacity, status | Belongs to a user (driver or owner) |
| documents | user\_id, vehicle\_id, doc\_type, file\_url, status | Reviewed by an admin |
| rides | rider\_id, driver\_id, pickup, destination, fare, status | Links a rider and a driver |
| ride\_locations | ride\_id, lat, lng, recorded\_at | Tracking points for one ride |
| rental\_jobs | business\_id, vehicle\_type, route\_or\_site, start\_date, details, status | Posted by a business |
| quotes | job\_id, owner\_id, vehicle\_id, price, status | One job has many quotes |
| bookings | job\_id, quote\_id, status, started\_at, completed\_at, delivery\_proof | Created when a quote is accepted |
| payments | booking\_id or ride\_id, amount, type, method, status, platform\_fee, payout\_amount | Links to a ride or booking |
| ratings | from\_user, to\_user, ride\_id or booking\_id, score, comment | Both sides rate after completion |
| notifications | user\_id, title, body, is\_read | Mirrors push messages |

Ride and booking statuses move forward only (for example requested, accepted, in progress, completed, or cancelled), and every change is written inside a database transaction.

## 10. API Design

All endpoints live under `/api/v1/`, so older Android builds keep working when the API changes. The OpenAPI spec is the contract: the Next.js client generates its API code from it, and the Flet app uses a small Python client written against it.

| Group | Example endpoints | Who can call |
| --- | --- | --- |
| Auth | `POST /auth/register`, `/auth/login`, `/auth/refresh` | Anyone |
| Profile | `GET/PUT /me`, `POST /me/documents` | Any signed-in user |
| Vehicles | `GET/POST /vehicles`, `PUT /vehicles/{id}` | Driver, owner |
| Rides | `POST /rides`, `POST /rides/{id}/accept`, `POST /rides/{id}/location`, `GET /rides/{id}`, `POST /rides/{id}/complete` | Rider, driver |
| Rental jobs | `POST /jobs`, `GET /jobs`, `GET /jobs/{id}` | Business, owner |
| Quotes | `POST /jobs/{id}/quotes`, `POST /quotes/{id}/accept` | Owner, business |
| Bookings | `GET /bookings`, `POST /bookings/{id}/start`, `/deliver`, `/confirm` | Owner, business |
| Payments | `POST /payments/initiate`, `/payments/{id}/confirm`, `/payments/{id}/fail` | Payer |
| Ratings | `POST /ratings` | Both sides after completion |
| Admin | `GET /admin/verifications`, `POST /admin/verifications/{id}/approve`, `GET /admin/bookings` | Admin |

**Conventions**

- JWT access tokens are short-lived; refresh tokens renew them.
- Errors return one JSON shape with a code and a message.
- List endpoints take `page` and `limit`.
- CORS allows only the Vercel domain and local development.

## 11. Simulated Payment System

Payments are simulated because MiMu is a lab project. The backend runs a fake gateway that behaves like a real one, so a real provider (SSLCommerz, aamarPay, bKash or Nagad) can replace it later without changing the web or mobile apps.

**Payment statuses:** `pending`, `held`, `released`, `refunded`, `failed`.

| Endpoint | What it simulates |
| --- | --- |
| `POST /payments/initiate` | Creates a pending payment and returns a fake checkout token |
| `POST /payments/{id}/confirm` | The payer completes checkout; status becomes `held` |
| `POST /payments/{id}/fail` | A failed checkout, for testing |

**Rules**

- Rental advances stay `held` until the job starts, then become `released` to the owner.
- A cancelled booking moves `held` to `refunded`.
- On release, the platform fee is subtracted and stored as `platform_fee` and `payout_amount`; the commission rate is a setting, since the pitch sets it after pilot tests.
- Both clients show a styled checkout screen with Pay and Fail buttons. They only call `initiate` and read the status.

## 12. Web Frontend (Next.js)

The web app starts only after the backend passes its gate. It is built admin-first, because the pitch needs verification before any driver can take a job.

1. Generate a typed API client from the OpenAPI spec.
2. Build login, token handling and role-based routing; keep tokens in httpOnly cookies.
3. Admin panel: verification queue, booking list, dispute handling, basic reports.
4. Business dashboard: post jobs, compare quotes, pay advances, confirm delivery, view invoices.
5. Simulated checkout page.
6. Deploy to Vercel and add the domain to the API's CORS list.

**Gate:** a full rental job runs from the web with no manual database edits.

## 13. Mobile App (Flet, Android)

Mobile work begins only when the backend is ready and tested, so the app is built and tested against a stable API.

**Flet notes**

- `flet build apk` and `flet build aab` package the Python app for Android; the build needs a JDK and the Android SDK.
- Maps use `flet-map`, which draws map tiles through flutter\_map; the Google Maps SDK is not part of it. GPS comes from `flet-geolocator`.
- Flet has no built-in push notifications. The OneSignal extension (`flet-onesignal`) covers push; verify it in a real APK early, because the desktop preview does not show notifications.
- Any binary Python package the app uses must have a prebuilt Android wheel.
- Flet is younger than Flutter and has fewer ready-made packages, so test every screen in an APK build, not only in the desktop preview.

1. Project setup, API client and secure token storage.
2. Login and role-based screens for rider, driver and owner.
3. Ride flow with flet-map: request, driver match, live tracking by polling, rating.
4. Rental flow: job list, quotes, booking status, delivery confirmation.
5. Simulated checkout screen.
6. Push notifications through OneSignal, then testing on a real Android device.
7. Release build with flet build aab as an App Bundle (`.aab`) if the project goes to Google Play; the developer account is a one-time $25 fee.

**Testing note:** the Android emulator reaches a local backend at `10.0.2.2`, not `localhost`.

**Gate:** a full ride and a full rental complete on a real phone against the deployed API.

## 14. Security and Privacy

- Serve everything over HTTPS; Android blocks plain HTTP by default.
- Hash passwords (bcrypt or argon2) and never log them.
- Check the user's role on every endpoint, and check ownership on every record (a rider reads only their own rides).
- Use short-lived access tokens and refresh tokens; web keeps tokens in httpOnly cookies, the Flet app in on-device storage.
- Validate all input with schemas, and use parameterized queries through the ORM.
- Store uploaded documents outside the public web root, and show them only to the owner and admins.
- Keep secrets (database password, JWT key, push-service key) in environment variables, never in the repository.
- Collect only the personal data the flows need, and keep driver location only for active rides.

## 15. Testing Plan

| Level | What is tested | Tool |
| --- | --- | --- |
| Unit | Fare calculation, commission, status transitions, permission checks | pytest |
| API | Every flow end to end: register, ride, job, quote, booking, payment, rating | pytest with a test MySQL database, and Swagger at `/docs` |
| Web | Login, role routing, admin verification, rental job through the dashboard | Manual checklist, then browser tests if time allows |
| Mobile | Ride and rental flows, push notifications, poor network behaviour | Android emulator, then a real device |
| Pilot | 150 to 200 users from the lab, mixed roles | Feedback form and error log review |

**Rule:** a phase ends only when its gate passes; no bug that blocks a core flow is carried into the next phase.

## 16. Development Roadmap

&#91;embedded content: roadmap · 3 phases, 3 gates\]

The backend is finished and tested first. The web app follows, and the Android app is built and tested only once the deployed API passes Gate 1. Phase dates are left open until the lab deadline is known.

## 17. Risks and Mitigations

| Risk | Effect | Mitigation |
| --- | --- | --- |
| PythonAnywhere does not support FastAPI or WebSockets well | Live tracking and deployment problems | Use polling; confirm ASGI status early; move to Render, Railway or Fly.io if needed |
| Free-plan outbound request limits | Push calls from the backend may be blocked | Test push early; upgrade the plan or move hosts |
| Backend takes longer than planned | Web and mobile start late | Fix the scope of Phase 1; cut the quote and ratings polish before the core flows |
| Few real drivers and owners for the demo | Matching cannot be shown | Seed test drivers and vehicles; use lab volunteers |
| API changes break the apps | Rework in web and mobile | Version the API; generate clients from OpenAPI |
| Payment simulation mistaken for real payments | Wrong expectations | Label the checkout screen as a simulation |

## 18. Future Work

These items come from the pitch's Expand step and business model, and sit outside the lab version:

- Real online payments through a Bangladeshi gateway.
- Recurring contracts and invoicing for factories and construction firms.
- Subscriptions for business customers, featured listings, insurance and financing partnerships.
- More routes and vehicle types, and more cities.
- iOS app, if demand justifies it.
- Market size, still to be sourced.