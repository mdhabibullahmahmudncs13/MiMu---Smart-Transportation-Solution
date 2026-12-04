# MiMu — Technical Requirements Document (TRD)

> **Project:** MiMu – Smart Transportation Solution
> **Author:** MD Habibullah Mahmud (Habib), CSE, NITER
> **Date:** November 2026
> **Version:** 1.0
> **Status:** Draft
> **Companion:** MiMu_PRD.md

---

## Table of Contents

1. [System Architecture & Component Diagram](#1-system-architecture--component-diagram)
2. [Backend Technical Spec](#2-backend-technical-spec)
3. [Database Design](#3-database-design)
4. [REST API Specification](#4-rest-api-specification)
5. [Authentication & Authorization](#5-authentication--authorization)
6. [Live Tracking Design](#6-live-tracking-design)
7. [Simulated Payment Engine](#7-simulated-payment-engine)
8. [File Upload & Document Storage](#8-file-upload--document-storage)
9. [Push Notification Integration](#9-push-notification-integration)
10. [Web Frontend Technical Spec](#10-web-frontend-technical-spec)
11. [Mobile App Technical Spec](#11-mobile-app-technical-spec)
12. [Security Implementation](#12-security-implementation)
13. [Testing Strategy & Tooling](#13-testing-strategy--tooling)
14. [Deployment & Hosting Configuration](#14-deployment--hosting-configuration)
15. [Third-party Integrations & Constraints](#15-third-party-integrations--constraints)

---

## 1. System Architecture & Component Diagram

### 1.1 High-Level Overview

```
┌──────────────────────────────────────────────────────────┐
│                        CLIENTS                           │
│                                                          │
│  ┌─────────────────────┐    ┌─────────────────────────┐  │
│  │  Next.js Web App    │    │  Flet Android App       │  │
│  │  (Vercel)           │    │  (APK / AAB)            │  │
│  │                     │    │                         │  │
│  │  - Admin Panel      │    │  - Rider screens        │  │
│  │  - Business Dash    │    │  - Driver screens       │  │
│  │  - Checkout UI      │    │  - Owner screens        │  │
│  └──────────┬──────────┘    └────────────┬────────────┘  │
│             │  HTTPS / REST               │  HTTPS / REST │
└─────────────┼─────────────────────────────┼──────────────┘
              │                             │
              ▼                             ▼
┌─────────────────────────────────────────────────────────┐
│               Python REST API (FastAPI)                  │
│               PythonAnywhere — HTTPS                     │
│                                                          │
│  /api/v1/auth    /api/v1/rides    /api/v1/jobs           │
│  /api/v1/me      /api/v1/quotes   /api/v1/bookings       │
│  /api/v1/vehicles /api/v1/payments /api/v1/ratings       │
│  /api/v1/admin   /api/v1/notifications                   │
│                                                          │
│  ┌────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │   Auth /   │  │  Business    │  │   Simulated      │  │
│  │   RBAC     │  │  Logic       │  │   Payment Engine │  │
│  │  Middleware│  │  (Services)  │  │                  │  │
│  └────────────┘  └──────────────┘  └──────────────────┘  │
└───────────────────────────┬─────────────────────────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
     ┌────────────┐  ┌───────────┐  ┌──────────────┐
     │   MySQL    │  │ File      │  │  OneSignal   │
     │ (PythonAny │  │ Storage   │  │  Push API    │
     │  where)    │  │ (local or │  │              │
     │            │  │  S3-like) │  │              │
     └────────────┘  └───────────┘  └──────────────┘
```

### 1.2 Component Responsibilities

| Component | Responsibility |
|---|---|
| **REST API** | All business logic, auth, state transitions, payment simulation |
| **MySQL** | Persistent state for all entities; transactional for bookings and payments |
| **File Storage** | Driver/owner document uploads; served only to owners and admins |
| **OneSignal** | Push notification delivery to Android devices |
| **Next.js Web** | Thin client — renders data from API; generates typed client from OpenAPI |
| **Flet Android** | Thin client — Python app packaged as APK; polls API for live data |

### 1.3 Key Architectural Decisions

| Decision | Choice | Reason |
|---|---|---|
| Transport | REST over HTTP/S (no WebSockets) | PythonAnywhere has no WebSocket support |
| Live tracking | Polling (3–5 s) | Fits REST + hosting constraints |
| Client model | Thin clients — logic in API only | Web and mobile can be built independently |
| API versioning | `/api/v1/` prefix | Older APK builds keep working after API changes |
| DB | MySQL (InnoDB) | Academic requirement |
| Payment | Simulated fake gateway | Lab project; designed for real gateway swap |

---

## 2. Backend Technical Spec

### 2.1 Framework & Language

| Item | Choice |
|---|---|
| Language | Python 3.11+ |
| Framework | FastAPI (preferred) — ASGI; fall back to Flask (WSGI) if PythonAnywhere has issues |
| ORM | SQLAlchemy 2.x (Core + ORM) with Alembic for migrations |
| Validation | Pydantic v2 (built into FastAPI) |
| Password hashing | `passlib[bcrypt]` |
| JWT | `python-jose[cryptography]` |
| HTTP client | `httpx` (for push notification calls) |
| File handling | `python-multipart` for uploads |
| Testing | `pytest`, `pytest-asyncio`, `httpx` (test client) |

### 2.2 Project Structure

```
backend/
├── app/
│   ├── main.py                  # FastAPI app factory, router registration, CORS
│   ├── config.py                # Settings from environment variables (pydantic BaseSettings)
│   ├── database.py              # SQLAlchemy engine, session factory, Base
│   │
│   ├── models/                  # SQLAlchemy ORM models (one file per table group)
│   │   ├── user.py
│   │   ├── vehicle.py
│   │   ├── ride.py
│   │   ├── rental.py
│   │   ├── payment.py
│   │   ├── rating.py
│   │   └── notification.py
│   │
│   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── vehicle.py
│   │   ├── ride.py
│   │   ├── rental.py
│   │   ├── payment.py
│   │   ├── rating.py
│   │   └── notification.py
│   │
│   ├── routers/                 # FastAPI routers (one per domain)
│   │   ├── auth.py
│   │   ├── profile.py
│   │   ├── vehicles.py
│   │   ├── rides.py
│   │   ├── jobs.py
│   │   ├── quotes.py
│   │   ├── bookings.py
│   │   ├── payments.py
│   │   ├── ratings.py
│   │   ├── notifications.py
│   │   └── admin.py
│   │
│   ├── services/                # Business logic (pure functions, no HTTP concerns)
│   │   ├── auth_service.py
│   │   ├── ride_service.py
│   │   ├── rental_service.py
│   │   ├── payment_service.py
│   │   ├── notification_service.py
│   │   └── matching_service.py
│   │
│   ├── core/
│   │   ├── security.py          # JWT creation, verification, password hashing
│   │   ├── dependencies.py      # FastAPI Depends: get_db, get_current_user, require_role
│   │   └── exceptions.py        # Custom HTTP exceptions and handlers
│   │
│   └── utils/
│       ├── geo.py               # Haversine distance calculation for driver matching
│       └── file_utils.py        # File validation, path helpers
│
├── migrations/                  # Alembic migration scripts
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│
├── tests/
│   ├── conftest.py              # Test DB setup, fixtures, test client
│   ├── test_auth.py
│   ├── test_rides.py
│   ├── test_rental.py
│   ├── test_payments.py
│   └── test_admin.py
│
├── uploads/                     # Document uploads (outside web root)
├── .env                         # Environment variables (never committed)
├── .env.example                 # Template for .env
├── requirements.txt
├── alembic.ini
└── README.md
```

### 2.3 Configuration (Environment Variables)

All secrets and environment-specific values are loaded via `pydantic BaseSettings` from a `.env` file. Never hardcoded.

```env
# .env.example
APP_ENV=development                     # development | production
SECRET_KEY=changeme                     # JWT signing secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

DATABASE_URL=mysql+pymysql://user:pass@host/mimu_db

UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE_MB=10

ONESIGNAL_APP_ID=
ONESIGNAL_API_KEY=

COMMISSION_RATE=0.10                    # 10% platform fee
CORS_ORIGINS=https://your-app.vercel.app,http://localhost:3000
```

### 2.4 Middleware Stack

| Order | Middleware | Purpose |
|---|---|---|
| 1 | `CORSMiddleware` | Allow Vercel domain + localhost; block all others |
| 2 | `TrustedHostMiddleware` | Restrict accepted `Host` headers in production |
| 3 | JWT extraction | Via `Depends(get_current_user)` on protected routes |
| 4 | Role check | Via `Depends(require_role(...))` on role-restricted routes |
| 5 | Request validation | Pydantic schemas on request body automatically |

### 2.5 Error Response Shape

All errors return a consistent JSON body:

```json
{
  "code": "RIDE_NOT_FOUND",
  "message": "Ride with ID 42 does not exist.",
  "detail": null
}
```

Standard HTTP status codes: `400` (bad input), `401` (unauthenticated), `403` (forbidden), `404` (not found), `409` (conflict), `422` (validation), `500` (server error).

### 2.6 Driver Matching Algorithm

When a rider submits a ride request:

1. Query `driver_profiles` where `is_online = TRUE` and `status = 'approved'`.
2. Join with `users` to confirm `role = 'driver'` and `is_active = TRUE`.
3. For each candidate, compute Haversine distance from rider's pickup to `(last_lat, last_lng)`.
4. Filter to candidates within a configurable radius (default: 5 km).
5. Sort ascending by distance; return the top candidate.
6. Notify that driver via push; set a timeout (e.g., 30 s). If not accepted, move to next.

```python
# utils/geo.py
import math

def haversine_km(lat1, lng1, lat2, lng2) -> float:
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
```

---

## 3. Database Design

### 3.1 Conventions

- Engine: **InnoDB** (supports foreign keys and transactions).
- Charset: `utf8mb4` on all tables and columns.
- Every table has: `id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY`, `created_at DATETIME DEFAULT CURRENT_TIMESTAMP`, `updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP`.
- Money: `DECIMAL(12,2)` — never `FLOAT`.
- Coordinates: `DECIMAL(9,6)`.
- Statuses: `ENUM` or `VARCHAR(20)` with a `CHECK` constraint where MySQL version allows.

### 3.2 DDL

```sql
-- ─────────────────────────────────────────────
-- users
-- ─────────────────────────────────────────────
CREATE TABLE users (
    id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(120)  NOT NULL,
    phone         VARCHAR(20)   NOT NULL UNIQUE,
    email         VARCHAR(120)  NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    role          ENUM('rider','driver','owner','business','admin') NOT NULL,
    is_active     BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- driver_profiles
-- ─────────────────────────────────────────────
CREATE TABLE driver_profiles (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     INT UNSIGNED  NOT NULL UNIQUE,
    license_no  VARCHAR(60)   NOT NULL,
    status      ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
    is_online   BOOLEAN       NOT NULL DEFAULT FALSE,
    last_lat    DECIMAL(9,6)  NULL,
    last_lng    DECIMAL(9,6)  NULL,
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_dp_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- vehicles
-- ─────────────────────────────────────────────
CREATE TABLE vehicles (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    owner_id    INT UNSIGNED  NOT NULL,
    type        ENUM('bike','car','bus','truck','industrial') NOT NULL,
    plate_no    VARCHAR(30)   NOT NULL UNIQUE,
    capacity    SMALLINT UNSIGNED NULL,
    status      ENUM('pending','approved','rejected','inactive') NOT NULL DEFAULT 'pending',
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_veh_owner FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- documents
-- ─────────────────────────────────────────────
CREATE TABLE documents (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     INT UNSIGNED  NOT NULL,
    vehicle_id  INT UNSIGNED  NULL,
    doc_type    VARCHAR(60)   NOT NULL,   -- e.g. 'nid', 'license', 'registration'
    file_url    VARCHAR(500)  NOT NULL,
    status      ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
    reject_reason VARCHAR(255) NULL,
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_doc_user    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    CONSTRAINT fk_doc_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- rides
-- ─────────────────────────────────────────────
CREATE TABLE rides (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    rider_id        INT UNSIGNED  NOT NULL,
    driver_id       INT UNSIGNED  NULL,
    vehicle_id      INT UNSIGNED  NULL,
    pickup_lat      DECIMAL(9,6)  NOT NULL,
    pickup_lng      DECIMAL(9,6)  NOT NULL,
    pickup_label    VARCHAR(255)  NULL,
    dest_lat        DECIMAL(9,6)  NOT NULL,
    dest_lng        DECIMAL(9,6)  NOT NULL,
    dest_label      VARCHAR(255)  NULL,
    vehicle_type    ENUM('bike','car') NOT NULL,
    fare            DECIMAL(12,2) NULL,
    status          ENUM('requested','accepted','in_progress','completed','cancelled') NOT NULL DEFAULT 'requested',
    created_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_ride_rider  FOREIGN KEY (rider_id)  REFERENCES users(id),
    CONSTRAINT fk_ride_driver FOREIGN KEY (driver_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- ride_locations
-- ─────────────────────────────────────────────
CREATE TABLE ride_locations (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    ride_id     INT UNSIGNED  NOT NULL,
    lat         DECIMAL(9,6)  NOT NULL,
    lng         DECIMAL(9,6)  NOT NULL,
    recorded_at DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_rloc_ride FOREIGN KEY (ride_id) REFERENCES rides(id) ON DELETE CASCADE,
    INDEX idx_rloc_ride_time (ride_id, recorded_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- rental_jobs
-- ─────────────────────────────────────────────
CREATE TABLE rental_jobs (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    business_id     INT UNSIGNED  NOT NULL,
    vehicle_type    ENUM('bus','truck','industrial') NOT NULL,
    route_or_site   VARCHAR(255)  NOT NULL,
    start_date      DATE          NOT NULL,
    details         TEXT          NULL,
    status          ENUM('open','quoted','confirmed','in_progress','completed','cancelled') NOT NULL DEFAULT 'open',
    created_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_job_business FOREIGN KEY (business_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- quotes
-- ─────────────────────────────────────────────
CREATE TABLE quotes (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    job_id      INT UNSIGNED  NOT NULL,
    owner_id    INT UNSIGNED  NOT NULL,
    vehicle_id  INT UNSIGNED  NOT NULL,
    price       DECIMAL(12,2) NOT NULL,
    status      ENUM('pending','accepted','declined') NOT NULL DEFAULT 'pending',
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_quote_job     FOREIGN KEY (job_id)     REFERENCES rental_jobs(id),
    CONSTRAINT fk_quote_owner   FOREIGN KEY (owner_id)   REFERENCES users(id),
    CONSTRAINT fk_quote_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- bookings
-- ─────────────────────────────────────────────
CREATE TABLE bookings (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    job_id          INT UNSIGNED  NOT NULL UNIQUE,
    quote_id        INT UNSIGNED  NOT NULL UNIQUE,
    status          ENUM('pending','confirmed','in_progress','completed','cancelled') NOT NULL DEFAULT 'pending',
    started_at      DATETIME      NULL,
    completed_at    DATETIME      NULL,
    delivery_proof  VARCHAR(500)  NULL,   -- file URL or delivery code
    created_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_booking_job   FOREIGN KEY (job_id)   REFERENCES rental_jobs(id),
    CONSTRAINT fk_booking_quote FOREIGN KEY (quote_id) REFERENCES quotes(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- payments
-- ─────────────────────────────────────────────
CREATE TABLE payments (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    booking_id      INT UNSIGNED  NULL,
    ride_id         INT UNSIGNED  NULL,
    amount          DECIMAL(12,2) NOT NULL,
    type            ENUM('ride_fare','rental_advance','rental_balance') NOT NULL,
    method          VARCHAR(30)   NOT NULL DEFAULT 'simulated',
    status          ENUM('pending','held','released','refunded','failed') NOT NULL DEFAULT 'pending',
    platform_fee    DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    payout_amount   DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    checkout_token  VARCHAR(255)  NULL,   -- fake token returned to client
    created_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_pay_booking FOREIGN KEY (booking_id) REFERENCES bookings(id),
    CONSTRAINT fk_pay_ride    FOREIGN KEY (ride_id)    REFERENCES rides(id),
    CONSTRAINT chk_pay_ref CHECK (booking_id IS NOT NULL OR ride_id IS NOT NULL)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- ratings
-- ─────────────────────────────────────────────
CREATE TABLE ratings (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    from_user   INT UNSIGNED  NOT NULL,
    to_user     INT UNSIGNED  NOT NULL,
    ride_id     INT UNSIGNED  NULL,
    booking_id  INT UNSIGNED  NULL,
    score       TINYINT UNSIGNED NOT NULL,   -- 1–5
    comment     TEXT          NULL,
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_rating_from    FOREIGN KEY (from_user)  REFERENCES users(id),
    CONSTRAINT fk_rating_to      FOREIGN KEY (to_user)    REFERENCES users(id),
    CONSTRAINT fk_rating_ride    FOREIGN KEY (ride_id)    REFERENCES rides(id),
    CONSTRAINT fk_rating_booking FOREIGN KEY (booking_id) REFERENCES bookings(id),
    CONSTRAINT chk_rating_ref CHECK (ride_id IS NOT NULL OR booking_id IS NOT NULL),
    CONSTRAINT chk_rating_score CHECK (score BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────────
-- notifications
-- ─────────────────────────────────────────────
CREATE TABLE notifications (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     INT UNSIGNED  NOT NULL,
    title       VARCHAR(120)  NOT NULL,
    body        TEXT          NOT NULL,
    is_read     BOOLEAN       NOT NULL DEFAULT FALSE,
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_notif_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_notif_user_unread (user_id, is_read)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### 3.3 Indexes

| Table | Index | Columns | Purpose |
|---|---|---|---|
| `users` | UNIQUE | `phone`, `email` | Prevent duplicate accounts |
| `driver_profiles` | COMPOSITE | `is_online`, `status` | Driver matching query |
| `rides` | INDEX | `rider_id`, `status` | Rider's active ride lookup |
| `rides` | INDEX | `driver_id`, `status` | Driver's active ride lookup |
| `rental_jobs` | INDEX | `vehicle_type`, `status` | Owner browsing open jobs |
| `quotes` | INDEX | `job_id`, `status` | Business viewing quotes per job |
| `ride_locations` | COMPOSITE | `ride_id`, `recorded_at` | Latest location fetch |
| `notifications` | COMPOSITE | `user_id`, `is_read` | Unread count + feed |

### 3.4 Migration Strategy

- **Tool:** Alembic (SQLAlchemy's migration toolkit).
- Every schema change gets its own migration script in `migrations/versions/`.
- Migrations run on deploy before the app starts.
- Never alter production columns in-place; prefer additive changes (add nullable column, backfill, add constraint).
- Rollback scripts (`downgrade()`) are required on every migration.

```bash
# Generate a new migration
alembic revision --autogenerate -m "add_delivery_code_to_bookings"

# Apply all pending migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

---

## 4. REST API Specification

### 4.1 Conventions

- Base path: `/api/v1/`
- Content-Type: `application/json` (except file uploads: `multipart/form-data`)
- Authorization: `Authorization: Bearer <access_token>` on all authenticated endpoints
- Pagination: `?page=1&limit=20` on all list endpoints; response includes `total`, `page`, `limit`, `items`
- Dates: ISO 8601 (`2026-11-20T18:00:00Z`)

### 4.2 Paginated Response Envelope

```json
{
  "total": 85,
  "page": 1,
  "limit": 20,
  "items": [ ... ]
}
```

### 4.3 Auth Endpoints

#### `POST /api/v1/auth/register`
```json
// Request
{
  "name": "Rahim Uddin",
  "phone": "01712345678",
  "email": "rahim@example.com",
  "password": "SecurePass123!",
  "role": "rider"   // rider | driver | owner | business
}

// Response 201
{
  "id": 1,
  "name": "Rahim Uddin",
  "email": "rahim@example.com",
  "role": "rider"
}
```

#### `POST /api/v1/auth/login`
```json
// Request
{ "email": "rahim@example.com", "password": "SecurePass123!" }

// Response 200
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### `POST /api/v1/auth/refresh`
```json
// Request
{ "refresh_token": "eyJ..." }

// Response 200
{ "access_token": "eyJ...", "expires_in": 1800 }
```

### 4.4 Ride Endpoints

#### `POST /api/v1/rides` — Rider creates ride request
```json
// Request
{
  "vehicle_type": "bike",
  "pickup_lat": 23.8103, "pickup_lng": 90.4125, "pickup_label": "Mirpur 10",
  "dest_lat": 23.7461,   "dest_lng": 90.3760,   "dest_label": "Dhanmondi 27"
}

// Response 201
{ "id": 55, "status": "requested", "created_at": "2026-11-20T18:00:00Z" }
```

#### `POST /api/v1/rides/{id}/accept` — Driver accepts
```json
// Response 200
{ "id": 55, "status": "accepted", "rider": { "name": "Rahim", "phone": "017..." } }
```

#### `POST /api/v1/rides/{id}/location` — Driver posts location update
```json
// Request
{ "lat": 23.8010, "lng": 90.4100 }
// Response 200 { "recorded": true }
```

#### `GET /api/v1/rides/{id}` — Get current ride state (Rider or Driver)
```json
// Response 200
{
  "id": 55, "status": "in_progress",
  "driver": { "name": "Karim", "vehicle_plate": "DHA-1234" },
  "last_location": { "lat": 23.800, "lng": 90.410, "recorded_at": "..." },
  "fare": null
}
```

#### `POST /api/v1/rides/{id}/complete` — Driver completes ride
```json
// Response 200
{ "id": 55, "status": "completed", "fare": 85.00 }
```

### 4.5 Rental Job Endpoints

#### `POST /api/v1/jobs` — Business posts job
```json
// Request
{
  "vehicle_type": "truck",
  "route_or_site": "Chittagong Port → Dhaka Depot",
  "start_date": "2026-12-01",
  "details": "20-tonne cement bags, overnight delivery"
}
// Response 201 { "id": 10, "status": "open" }
```

#### `POST /api/v1/jobs/{id}/quotes` — Owner sends quote
```json
// Request
{ "vehicle_id": 7, "price": 15000.00 }
// Response 201 { "id": 33, "status": "pending" }
```

#### `POST /api/v1/quotes/{id}/accept` — Business accepts quote
```json
// Response 200
{ "booking_id": 22, "status": "confirmed", "advance_amount": 5000.00 }
```

### 4.6 Booking Lifecycle Endpoints

| Endpoint | Actor | Status Transition |
|---|---|---|
| `POST /bookings/{id}/start` | Owner | `confirmed → in_progress`; advance released |
| `POST /bookings/{id}/deliver` | Owner | Uploads proof; `in_progress → awaiting_confirmation` |
| `POST /bookings/{id}/confirm` | Business | `awaiting_confirmation → completed`; balance payment triggered |

### 4.7 Payment Endpoints

#### `POST /api/v1/payments/initiate`
```json
// Request
{ "booking_id": 22, "type": "rental_advance", "amount": 5000.00 }
// Response 201
{ "id": 99, "status": "pending", "checkout_token": "fake_tok_abc123" }
```

#### `POST /api/v1/payments/{id}/confirm`
```json
// Response 200
{ "id": 99, "status": "held" }
```

#### `POST /api/v1/payments/{id}/fail`
```json
// Response 200
{ "id": 99, "status": "failed" }
```

---

## 5. Authentication & Authorization

### 5.1 Token Strategy

| Token | Lifetime | Storage (Web) | Storage (Mobile) |
|---|---|---|---|
| Access token (JWT) | 30 minutes | httpOnly cookie | Secure on-device storage |
| Refresh token (JWT) | 7 days | httpOnly cookie | Secure on-device storage |

### 5.2 JWT Payload

```json
{
  "sub": "42",           // user ID as string
  "role": "driver",
  "type": "access",      // "access" | "refresh"
  "iat": 1700000000,
  "exp": 1700001800
}
```

- Signed with `HS256` and the `SECRET_KEY` from environment.
- Access token is verified on every protected request via `Depends(get_current_user)`.
- Refresh token is verified only on `/auth/refresh`.

### 5.3 Role-Based Access Control (RBAC)

```python
# core/dependencies.py
from fastapi import Depends, HTTPException, status
from app.core.security import decode_token

def require_role(*roles: str):
    def checker(current_user=Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")
        return current_user
    return checker

# Usage in routers
@router.post("/rides")
def create_ride(rider=Depends(require_role("rider")), ...):
    ...
```

### 5.4 Ownership Checks

Beyond role checks, every endpoint that returns or modifies a specific record verifies that the calling user owns that record:

```python
ride = db.query(Ride).filter_by(id=ride_id).first()
if not ride:
    raise HTTPException(404)
if ride.rider_id != current_user.id and ride.driver_id != current_user.id:
    raise HTTPException(403)
```

Admins bypass ownership checks for oversight endpoints.

---

## 6. Live Tracking Design

### 6.1 Why Polling

PythonAnywhere does not support WebSockets or long-polling. The tracking mechanism therefore uses short-interval HTTP polling:

- Driver POSTs location every 3–5 seconds → `POST /rides/{id}/location`
- Rider GETs ride state every 3–5 seconds → `GET /rides/{id}` (includes `last_location`)

### 6.2 Driver Location Update Flow

```
Driver device (Flet + flet-geolocator)
    │  every 3–5 s while ride status = in_progress
    ▼
POST /api/v1/rides/{id}/location  { lat, lng }
    │
    ▼
Backend:
  1. Verify ride exists and driver_id matches current_user.id
  2. INSERT into ride_locations (ride_id, lat, lng, recorded_at)
  3. UPDATE driver_profiles SET last_lat=lat, last_lng=lng WHERE user_id=driver_id
  4. Return { "recorded": true }
```

### 6.3 Rider Location Polling Flow

```
Rider device (Flet)
    │  every 3–5 s while ride status = accepted or in_progress
    ▼
GET /api/v1/rides/{id}
    │
    ▼
Backend:
  SELECT r.*, rl.lat, rl.lng, rl.recorded_at
  FROM rides r
  LEFT JOIN ride_locations rl ON rl.ride_id = r.id
  WHERE r.id = ? ORDER BY rl.recorded_at DESC LIMIT 1
    │
    ▼
Response includes last_location { lat, lng, recorded_at }
    │
    ▼
Rider app updates driver marker on flet-map
```

### 6.4 Location Data Retention

- `ride_locations` stores all points for a ride (useful for route replay and dispute resolution).
- After ride completion, old location rows can be archived or deleted after 30 days (configurable).
- `driver_profiles.last_lat/last_lng` is overwritten on every update (live position only).

---

## 7. Simulated Payment Engine

### 7.1 State Machine

```
                  ┌─────────┐
                  │ pending │  ◄── created by /payments/initiate
                  └────┬────┘
           ┌───────────┴────────────┐
           ▼                        ▼
        ┌──────┐               ┌────────┐
        │ held │               │ failed │  ◄── /payments/{id}/fail
        └──┬───┘               └────────┘
           │
     ┌─────┴──────┐
     ▼            ▼
┌──────────┐  ┌──────────┐
│ released │  │ refunded │
└──────────┘  └──────────┘
```

| Transition | Trigger | Who |
|---|---|---|
| `pending → held` | `/payments/{id}/confirm` | Payer (rider / business) |
| `pending → failed` | `/payments/{id}/fail` | Payer (test path) |
| `held → released` | Booking starts (rental) or ride completes (ride) | System (service layer) |
| `held → refunded` | Booking cancelled before job starts | System (service layer) |

### 7.2 Transaction Safety

All payment state transitions execute inside a database transaction:

```python
# services/payment_service.py
from sqlalchemy.orm import Session

def release_payment(db: Session, payment_id: int):
    with db.begin():                        # atomic transaction
        payment = db.query(Payment).filter_by(id=payment_id).with_for_update().first()
        if payment.status != "held":
            raise ValueError("Payment is not in held state")
        commission = float(payment.amount) * settings.COMMISSION_RATE
        payment.platform_fee   = commission
        payment.payout_amount  = float(payment.amount) - commission
        payment.status         = "released"
        db.add(payment)
    # commit happens on context exit; rollback on exception
```

### 7.3 Fake Checkout Token

`initiate` generates a random token to simulate a gateway redirect URL:

```python
import secrets
checkout_token = secrets.token_urlsafe(24)   # e.g. "fake_tok_XyZ1234..."
```

The token is stored in `payments.checkout_token` and returned to the client. The client displays it in the checkout UI; it has no cryptographic significance in the lab version.

---

## 8. File Upload & Document Storage

### 8.1 Upload Endpoint

```
POST /api/v1/me/documents
Content-Type: multipart/form-data

Fields:
  doc_type: string   (nid | license | vehicle_registration | other)
  file:     binary   (JPEG, PNG, or PDF)
  vehicle_id: int?   (optional, for vehicle documents)
```

### 8.2 Validation Rules

| Rule | Value |
|---|---|
| Max file size | 10 MB (configurable via `MAX_UPLOAD_SIZE_MB`) |
| Allowed MIME types | `image/jpeg`, `image/png`, `application/pdf` |
| File name | Sanitized; stored as `{user_id}_{doc_type}_{uuid4}.{ext}` |
| Storage path | `UPLOAD_DIR/{user_id}/` — outside the web root |

### 8.3 Serving Documents

Documents are **never served as static files**. A signed-access endpoint reads and streams the file:

```
GET /api/v1/me/documents/{id}/file
```

- Requires authentication.
- Only the document owner or an admin can access.
- Streams the file with the original MIME type as `Content-Type`.

### 8.4 Future-Proofing

The `file_url` field stores a path string. To migrate to S3-compatible object storage (e.g., MinIO, AWS S3), replace the local path with an S3 key; the serving endpoint stays the same.

---

## 9. Push Notification Integration

### 9.1 Provider

**OneSignal** via the `flet-onesignal` Flet extension. Push is Android-only for the lab.

### 9.2 Architecture

```
Backend service layer
    │  httpx.post(ONESIGNAL_API_URL, headers={"Authorization": "Basic <API_KEY>"}, json=payload)
    ▼
OneSignal API  →  FCM  →  Android device
```

### 9.3 Notification Triggers

| Event | Recipient | Title | Body |
|---|---|---|---|
| Ride request created | Nearest driver | "New Ride Request" | "Pickup: {pickup_label}" |
| Ride accepted | Rider | "Driver Found!" | "{driver_name} is on the way" |
| New quote received | Business | "New Quote" | "{owner_name} quoted ৳{price}" |
| Quote accepted | Owner | "Quote Accepted" | "Job #{job_id} confirmed. Pay advance." |
| Job started | Business | "Job Started" | "Owner has started the job" |
| Delivery submitted | Business | "Delivery Proof Submitted" | "Please confirm delivery" |
| Payment released | Owner | "Payment Released" | "৳{payout_amount} payout processed" |

### 9.4 Fallback: In-App Notifications

Every push also inserts a row into the `notifications` table. The app reads this on login and on each screen load, so users never miss an event even if push fails.

### 9.5 Hosting Constraint

PythonAnywhere's free plan restricts outbound HTTP to an allowlist. OneSignal's API domain must be added, or the backend must be moved to Render, Railway, or Fly.io. **Test push in a real APK in Phase 1.**

---

## 10. Web Frontend Technical Spec

### 10.1 Framework & Language

| Item | Choice |
|---|---|
| Framework | Next.js 14+ (App Router) |
| Language | TypeScript |
| Styling | Tailwind CSS |
| API client | Auto-generated from OpenAPI spec (`openapi-typescript-codegen` or `orval`) |
| Auth | httpOnly cookies via Next.js API routes (no token exposure to JS) |
| State | React Query (TanStack Query) for server state |
| Maps (admin) | Leaflet.js (optional, for booking oversight map) |

### 10.2 Project Structure

```
web/
├── app/
│   ├── layout.tsx
│   ├── page.tsx                   # Public landing / redirect
│   ├── (auth)/
│   │   ├── login/page.tsx
│   │   └── register/page.tsx
│   ├── admin/
│   │   ├── layout.tsx             # Admin role guard
│   │   ├── verifications/page.tsx
│   │   ├── bookings/page.tsx
│   │   └── reports/page.tsx
│   └── business/
│       ├── layout.tsx             # Business role guard
│       ├── jobs/page.tsx
│       ├── jobs/[id]/page.tsx
│       └── checkout/page.tsx
│
├── components/
│   ├── ui/                        # Reusable UI (Button, Card, Badge, Table)
│   ├── admin/                     # Admin-specific components
│   └── business/                  # Business-specific components
│
├── lib/
│   ├── api/                       # Generated API client
│   ├── auth.ts                    # Token read/write helpers (server-side only)
│   └── utils.ts
│
├── middleware.ts                   # Next.js middleware: role-based route protection
├── next.config.js
├── tailwind.config.js
└── .env.local                     # NEXT_PUBLIC_API_URL=...
```

### 10.3 Authentication Flow (Web)

```
1. User submits login form
2. Next.js API route: POST /api/v1/auth/login → receives tokens
3. Tokens stored in httpOnly, Secure, SameSite=Strict cookies
4. middleware.ts reads cookie, decodes role, redirects to correct dashboard
5. On every API call, the cookie is sent automatically (same-origin)
6. On 401 response, middleware triggers token refresh or redirects to login
```

### 10.4 Admin-First Build Order

1. Auth pages (login, role guard)
2. Admin verification queue (document viewer + approve/reject)
3. Admin booking list
4. Business job posting form
5. Business quote comparison + accept
6. Simulated checkout page
7. Business delivery confirmation

### 10.5 OpenAPI Client Generation

```bash
# After backend is running and /openapi.json is available:
npx openapi-typescript-codegen \
  --input http://localhost:8000/openapi.json \
  --output ./lib/api \
  --client fetch
```

Regenerate whenever the backend API changes. Never hand-write API calls.

---

## 11. Mobile App Technical Spec

### 11.1 Framework & Language

| Item | Choice |
|---|---|
| Framework | Flet (Python, wraps Flutter) |
| Language | Python 3.11+ |
| Maps | flet-map (flutter_map / OpenStreetMap tiles) |
| GPS | flet-geolocator |
| Push | flet-onesignal |
| HTTP | `httpx` (async) |
| Token storage | `flet-secure-storage` or platform keychain via `keyring` |
| Build | `flet build apk` (debug/test), `flet build aab` (release) |

### 11.2 Project Structure

```
mobile-app/
├── main.py                    # Flet app entry point, routing
├── config.py                  # API base URL, constants
│
├── api/
│   ├── client.py              # httpx async client, token injection, refresh logic
│   ├── auth.py
│   ├── rides.py
│   ├── jobs.py
│   ├── bookings.py
│   ├── payments.py
│   └── notifications.py
│
├── screens/
│   ├── login.py
│   ├── register.py
│   │
│   ├── rider/
│   │   ├── home.py            # Request ride screen with flet-map
│   │   ├── tracking.py        # Live driver tracking (polling)
│   │   ├── checkout.py
│   │   └── history.py
│   │
│   ├── driver/
│   │   ├── home.py            # Online toggle, incoming requests
│   │   ├── active_ride.py     # Location posting loop
│   │   └── documents.py       # Upload NID, license
│   │
│   └── owner/
│       ├── job_list.py        # Browse open rental jobs
│       ├── quote_form.py
│       ├── booking_detail.py
│       └── documents.py
│
├── components/
│   ├── map_view.py            # Reusable flet-map wrapper
│   ├── status_badge.py
│   └── notification_bell.py
│
├── utils/
│   ├── storage.py             # Secure token read/write
│   └── polling.py             # Generic polling loop helper
│
├── requirements.txt           # Must use packages with Android wheels
└── pubspec.yaml               # Flet extension declarations
```

### 11.3 API Client Pattern

```python
# api/client.py
import httpx
from config import API_BASE_URL
from utils.storage import get_token, save_token

async def request(method: str, path: str, **kwargs):
    token = await get_token("access")
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient(base_url=API_BASE_URL) as client:
        resp = await client.request(method, path, headers=headers, **kwargs)
        if resp.status_code == 401:
            # Refresh and retry once
            new_token = await refresh_access_token()
            headers["Authorization"] = f"Bearer {new_token}"
            resp = await client.request(method, path, headers=headers, **kwargs)
        resp.raise_for_status()
        return resp.json()
```

### 11.4 Location Polling Loop (Driver)

```python
# utils/polling.py
import asyncio

async def poll(coroutine_fn, interval_s: int = 4, stop_event: asyncio.Event = None):
    while True:
        if stop_event and stop_event.is_set():
            break
        try:
            await coroutine_fn()
        except Exception as e:
            print(f"Poll error: {e}")
        await asyncio.sleep(interval_s)
```

### 11.5 Build & Test Notes

| Step | Command / Note |
|---|---|
| Desktop preview | `flet run main.py` — fast iteration; push & GPS not available |
| APK debug build | `flet build apk` — required to test push + GPS |
| Release build | `flet build aab` — for Google Play |
| Local backend URL | Use `http://10.0.2.2:8000` from the Android emulator |
| Deployed backend | HTTPS URL from PythonAnywhere |
| Binary packages | All `requirements.txt` packages must have Android `arm64-v8a` wheels; test early |

### 11.6 Flet-Specific Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Desktop preview hides push/GPS bugs | Build a real APK at the start of every new feature |
| Binary package missing Android wheel | Audit all deps before mobile phase; use pure-Python alternatives |
| flet-onesignal not receiving notifications | Test on a physical device (not emulator) early in Phase 3 |
| Map tiles not loading on device | Ensure the app has INTERNET permission; test on a real network |

---

## 12. Security Implementation

### 12.1 Transport

- All communication over HTTPS; PythonAnywhere provides a TLS certificate.
- Android `network_security_config.xml` does **not** allow cleartext traffic.
- Next.js runs on Vercel with TLS by default.

### 12.2 Password Security

```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)
```

Passwords are **never logged, never returned in API responses, never stored in plaintext**.

### 12.3 Input Validation

- All request bodies validated by Pydantic schemas before reaching business logic.
- File uploads validated for MIME type and size before writing to disk.
- Parameterized queries via SQLAlchemy ORM — no raw string interpolation.

### 12.4 Secret Management

| Secret | Storage |
|---|---|
| `SECRET_KEY` (JWT) | `.env` / PythonAnywhere environment variable |
| `DATABASE_URL` | `.env` / PythonAnywhere environment variable |
| `ONESIGNAL_API_KEY` | `.env` / PythonAnywhere environment variable |
| Vercel `NEXT_PUBLIC_API_URL` | Vercel environment variable |

`.env` is in `.gitignore`. `.env.example` with placeholder values is committed.

### 12.5 CORS

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,   # ["https://your-app.vercel.app", "http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 12.6 Document Access Control

- Uploaded files are stored in `UPLOAD_DIR` which is **outside the web-served directory**.
- Served only via the authenticated `/me/documents/{id}/file` endpoint.
- Admins can access all documents; users can only access their own.

---

## 13. Testing Strategy & Tooling

### 13.1 Test Stack

| Layer | Tool |
|---|---|
| Unit & API tests | `pytest`, `pytest-asyncio` |
| Test HTTP client | `httpx.AsyncClient` with FastAPI's `TestClient` |
| Test database | Separate MySQL database: `mimu_test` (created by `conftest.py`) |
| Coverage | `pytest-cov` |
| Linting | `ruff` |
| Type checking | `mypy` |

### 13.2 Test Structure

```python
# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from app.database import Base
from app.main import app
from httpx import AsyncClient

TEST_DB_URL = "mysql+pymysql://user:pass@localhost/mimu_test"

@pytest.fixture(scope="session", autouse=True)
def setup_db():
    engine = create_engine(TEST_DB_URL)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c
```

### 13.3 Core Test Cases

| Test File | Scenarios Covered |
|---|---|
| `test_auth.py` | Register (all roles), login, bad credentials, refresh, expired token |
| `test_rides.py` | Full ride lifecycle: request → accept → location updates → complete → rate |
| `test_rental.py` | Full rental lifecycle: post job → quote → accept → advance → start → deliver → confirm → rate |
| `test_payments.py` | Initiate, confirm, fail, release, refund, commission calculation |
| `test_admin.py` | Verification queue, approve, reject, booking oversight |
| `test_matching.py` | Driver found within radius, no driver available, driver offline |

### 13.4 Gate Criteria

| Gate | Automated Check |
|---|---|
| Gate 1 (Backend) | `pytest` passes with 0 failures on all core test files against `mimu_test` DB |
| Gate 2 (Web) | Manual checklist: full rental job from web UI with no DB edits |
| Gate 3 (Mobile) | Manual: full ride + full rental on a real Android phone against deployed API |

---

## 14. Deployment & Hosting Configuration

### 14.1 Backend — PythonAnywhere

| Step | Detail |
|---|---|
| Account | PythonAnywhere (free or paid; paid needed for unrestricted outbound) |
| Python | 3.11 via virtualenv |
| WSGI/ASGI | Confirm ASGI support; if unavailable use Flask (WSGI) instead of FastAPI |
| WSGI file | Point PythonAnywhere's WSGI file to `app.main:app` |
| Database | MySQL database created in PythonAnywhere dashboard |
| Static/uploads | `UPLOAD_DIR` set to a path inside the PythonAnywhere file system |
| HTTPS | Automatic via PythonAnywhere's domain (`*.pythonanywhere.com`) |
| Environment | Set all `.env` variables in PythonAnywhere's web app environment tab |
| Deploy script | `git pull && pip install -r requirements.txt && alembic upgrade head` |

**Alternative hosts** (drop-in, no code changes): Render, Railway, Fly.io — all support ASGI and unrestricted outbound.

### 14.2 Web — Vercel

| Step | Detail |
|---|---|
| Connect | Link GitHub repo to Vercel project |
| Build command | `npm run build` |
| Root directory | `web/` |
| Environment | `NEXT_PUBLIC_API_URL=https://your-api.pythonanywhere.com` |
| Domains | Add Vercel domain to backend `CORS_ORIGINS` |
| Preview deploys | Automatic on every PR (use a staging API URL) |

### 14.3 Mobile — Android Distribution

| Step | Detail |
|---|---|
| Debug testing | `flet build apk` → install via `adb install` or direct transfer |
| Release build | `flet build aab` → signed AAB for Google Play |
| Google Play | One-time \$25 developer account; upload AAB to internal testing first |
| API URL | Hardcoded to deployed HTTPS URL for release builds |
| Emulator | Use `http://10.0.2.2:8000` for local backend; deployed HTTPS for real device |

### 14.4 CI/CD (Recommended, Not Required for Lab)

```yaml
# .github/workflows/test.yml
name: Backend Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      mysql:
        image: mysql:8
        env:
          MYSQL_ROOT_PASSWORD: root
          MYSQL_DATABASE: mimu_test
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with: { python-version: "3.11" }
      - run: pip install -r backend/requirements.txt
      - run: pytest backend/tests/ --cov=app
        env:
          DATABASE_URL: mysql+pymysql://root:root@127.0.0.1/mimu_test
          SECRET_KEY: test_secret
```

---

## 15. Third-party Integrations & Constraints

### 15.1 Integration Summary

| Service | Purpose | SDK / Method | Constraint |
|---|---|---|---|
| **OneSignal** | Push notifications | REST API via `httpx`; `flet-onesignal` on device | PythonAnywhere free plan may block outbound; paid plan or host migration needed |
| **flet-map** | Map display (OSM tiles) | Flet extension (flutter_map) | No Google Maps; OSM tiles require INTERNET permission |
| **flet-geolocator** | GPS on Android | Flet extension | Requires `ACCESS_FINE_LOCATION` permission; not available on desktop preview |
| **OpenStreetMap** | Map tile provider | Tiles fetched client-side | No API key required; tile usage policy applies |
| **Alembic** | DB migrations | Python library | Must be run before every deploy |
| **Vercel** | Web hosting | Git integration | Add backend domain to CORS |
| **PythonAnywhere** | Backend hosting | WSGI/ASGI | ASGI support must be confirmed; free-plan outbound restrictions |

### 15.2 Dependency Audit Checklist (Mobile)

Before starting the mobile phase, verify that every `requirements.txt` package for the mobile app has an Android-compatible wheel:

- [ ] `httpx` — pure Python ✅
- [ ] `flet` — Flutter-backed ✅
- [ ] `flet-map` — verify Android wheel
- [ ] `flet-geolocator` — verify Android wheel
- [ ] `flet-onesignal` — verify Android wheel; test on real device
- [ ] `keyring` or `flet-secure-storage` — verify Android support

Replace any package lacking an Android wheel with a pure-Python alternative.

### 15.3 Future Gateway Swap

The simulated payment engine is designed to be replaced. When integrating a real gateway:

1. The `payments` router calls the real gateway instead of generating a fake token.
2. The gateway posts a webhook to a new `/payments/webhook` endpoint.
3. The webhook handler updates payment status (same state machine).
4. No changes are required to web or mobile checkout screens — they already only call `initiate` and read status.

---

*This TRD is the technical companion to MiMu_PRD.md. Both documents are authored by MD Habibullah Mahmud, November 2026.*
