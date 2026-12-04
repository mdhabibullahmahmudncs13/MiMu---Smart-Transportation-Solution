# MiMu — Entity Relationship Diagram (ERD)

> **Project:** MiMu – Smart Transportation Solution
> **Author:** MD Habibullah Mahmud (Habib), CSE, NITER
> **Date:** November 2026
> **Version:** 1.0
> **Companion:** MiMu_TRD.md · MiMu_PRD.md

---

## Mermaid ERD

```mermaid
erDiagram

    users {
        int id PK
        string name
        string phone
        string email
        string password_hash
        enum role
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    driver_profiles {
        int id PK
        int user_id FK
        string license_no
        enum status
        boolean is_online
        decimal last_lat
        decimal last_lng
        datetime created_at
        datetime updated_at
    }

    vehicles {
        int id PK
        int owner_id FK
        enum type
        string plate_no
        int capacity
        enum status
        datetime created_at
        datetime updated_at
    }

    documents {
        int id PK
        int user_id FK
        int vehicle_id FK
        string doc_type
        string file_url
        enum status
        string reject_reason
        datetime created_at
        datetime updated_at
    }

    rides {
        int id PK
        int rider_id FK
        int driver_id FK
        int vehicle_id FK
        decimal pickup_lat
        decimal pickup_lng
        string pickup_label
        decimal dest_lat
        decimal dest_lng
        string dest_label
        enum vehicle_type
        decimal fare
        enum status
        datetime created_at
        datetime updated_at
    }

    ride_locations {
        int id PK
        int ride_id FK
        decimal lat
        decimal lng
        datetime recorded_at
    }

    rental_jobs {
        int id PK
        int business_id FK
        enum vehicle_type
        string route_or_site
        date start_date
        text details
        enum status
        datetime created_at
        datetime updated_at
    }

    quotes {
        int id PK
        int job_id FK
        int owner_id FK
        int vehicle_id FK
        decimal price
        enum status
        datetime created_at
        datetime updated_at
    }

    bookings {
        int id PK
        int job_id FK
        int quote_id FK
        enum status
        datetime started_at
        datetime completed_at
        string delivery_proof
        datetime created_at
        datetime updated_at
    }

    payments {
        int id PK
        int booking_id FK
        int ride_id FK
        decimal amount
        enum type
        string method
        enum status
        decimal platform_fee
        decimal payout_amount
        string checkout_token
        datetime created_at
        datetime updated_at
    }

    ratings {
        int id PK
        int from_user FK
        int to_user FK
        int ride_id FK
        int booking_id FK
        int score
        text comment
        datetime created_at
    }

    notifications {
        int id PK
        int user_id FK
        string title
        text body
        boolean is_read
        datetime created_at
    }

    %% ─── Auth & Profile ───────────────────────────────────
    users ||--o| driver_profiles  : "has one"
    users ||--o{ vehicles         : "owns"
    users ||--o{ documents        : "uploads"

    %% ─── Ride Domain ───────────────────────────────────────
    users     ||--o{ rides          : "requests (rider)"
    users     ||--o{ rides          : "accepts (driver)"
    vehicles  ||--o{ rides          : "used in"
    rides     ||--o{ ride_locations : "tracked by"

    %% ─── Rental Domain ─────────────────────────────────────
    users        ||--o{ rental_jobs : "posts (business)"
    rental_jobs  ||--o{ quotes      : "receives"
    users        ||--o{ quotes      : "sends (owner)"
    vehicles     ||--o{ quotes      : "offered in"
    rental_jobs  ||--|| bookings    : "results in"
    quotes       ||--|| bookings    : "confirmed as"

    %% ─── Payment Domain ────────────────────────────────────
    bookings ||--o{ payments : "paid via"
    rides    ||--o{ payments : "paid via"

    %% ─── Ratings & Notifications ───────────────────────────
    users    ||--o{ ratings       : "gives"
    users    ||--o{ ratings       : "receives"
    rides    ||--o{ ratings       : "rated after"
    bookings ||--o{ ratings       : "rated after"
    users    ||--o{ notifications : "receives"

    %% ─── Document ↔ Vehicle ────────────────────────────────
    vehicles ||--o{ documents : "documented by"
```

---

## Relationship Narrative

### 1. `users` → `driver_profiles` (One-to-One, optional)

A `users` record with `role = 'driver'` has **exactly one** `driver_profiles` row. This profile stores the driver's license number, verification status (`pending / approved / rejected`), online/offline toggle, and their most recent GPS coordinates. Users with other roles (rider, owner, business, admin) have no `driver_profiles` row.

---

### 2. `users` → `vehicles` (One-to-Many)

A user with `role = 'driver'` or `role = 'owner'` can register **one or more** vehicles. Each `vehicles` row has an `owner_id` pointing back to the `users` table. Vehicles also carry a verification status and must be approved by an admin before they can be used in rides or quoted on rental jobs.

---

### 3. `users` → `documents` (One-to-Many)

Any user (driver or owner) can upload **multiple documents** (NID, driving licence, vehicle registration, etc.). Each `documents` row links to the uploading user via `user_id`. When a document is for a specific vehicle, `vehicle_id` is also set. Admins review documents and update their status to `approved` or `rejected`.

---

### 4. `vehicles` → `documents` (One-to-Many)

A vehicle can have **multiple supporting documents** (registration certificate, fitness certificate, etc.). These documents point to both the owning `user_id` and the `vehicle_id` they describe, allowing admins to audit a vehicle's full document history independently of the owner's personal documents.

---

### 5. `users` → `rides` (One-to-Many, two roles)

The `rides` table holds two foreign keys into `users`:

- **`rider_id`** — the user who requested the ride (`role = 'rider'`).
- **`driver_id`** — the user who accepted the ride (`role = 'driver'`); NULL until a driver accepts.

A single rider can have many rides over time. A single driver can serve many rides over time. Each ride belongs to exactly one rider and at most one driver.

---

### 6. `vehicles` → `rides` (One-to-Many)

When a driver accepts a ride, the specific vehicle they are using is recorded in `rides.vehicle_id`. One vehicle can appear on many historical ride records.

---

### 7. `rides` → `ride_locations` (One-to-Many)

While a ride is `in_progress`, the driver's device posts GPS coordinates every 3–5 seconds. Each coordinate is stored as a separate `ride_locations` row, giving a full breadcrumb trail for the ride. This trail supports live map display (rider polls the latest point) and post-ride dispute resolution.

---

### 8. `users` → `rental_jobs` (One-to-Many)

A user with `role = 'business'` can post **many rental jobs** over time. Each `rental_jobs` row references the posting business via `business_id`. Jobs move through a forward-only status chain: `open → quoted → confirmed → in_progress → completed / cancelled`.

---

### 9. `rental_jobs` → `quotes` (One-to-Many)

An open rental job can attract **many quotes** from different verified vehicle owners. Each `quotes` row links to its parent job (`job_id`), the submitting owner (`owner_id`), and the vehicle being offered (`vehicle_id`). When the business accepts one quote, all other quotes for that job are automatically set to `declined`.

---

### 10. `users` → `quotes` (One-to-Many)

A user with `role = 'owner'` can submit quotes on **many different jobs**. The `owner_id` on `quotes` tracks which owner submitted each quote.

---

### 11. `vehicles` → `quotes` (One-to-Many)

An owner selects a specific vehicle when submitting a quote. That vehicle's `id` is stored in `quotes.vehicle_id`. One vehicle can be offered across many (sequential) quotes over its lifetime.

---

### 12. `rental_jobs` → `bookings` (One-to-One)

When a business accepts a quote, **exactly one** `bookings` record is created for that job. The booking is the operational record for the confirmed job: it tracks start time, completion time, and the delivery proof. A rental job can only ever result in one booking (once a quote is accepted, the job is locked).

---

### 13. `quotes` → `bookings` (One-to-One)

The accepted quote is preserved in `bookings.quote_id`, recording which owner's bid was selected and at what price. This prevents the original quote price from being lost if the owner later updates their profile.

---

### 14. `rides` → `payments` (One-to-Many)

After a ride completes, a `payments` record is created linked via `ride_id`. Although typically one payment per ride, the schema supports multiple records (e.g., an initial failed attempt followed by a successful one).

---

### 15. `bookings` → `payments` (One-to-Many)

A booking generates **two payments**:
1. **Advance** — paid by the business when accepting the quote (status: `held`).
2. **Balance** — paid by the business after delivery confirmation (status: `released`).

Both are linked to the same `booking_id`. The `type` column (`rental_advance` / `rental_balance`) distinguishes them.

---

### 16. `users` → `ratings` (One-to-Many, two roles: giver and receiver)

The `ratings` table has two foreign keys into `users`:

- **`from_user`** — the user submitting the rating.
- **`to_user`** — the user being rated.

After a ride, the rider rates the driver and the driver rates the rider — producing two rows. After a booking, the business rates the owner and the owner rates the business — producing two more rows.

---

### 17. `rides` → `ratings` (One-to-Many)

Each completed ride can produce up to two `ratings` rows (one from each party). The `ride_id` on `ratings` links the rating to the specific ride it covers.

---

### 18. `bookings` → `ratings` (One-to-Many)

Each completed booking can produce up to two `ratings` rows. The `booking_id` on `ratings` links the rating to the specific booking it covers.

---

### 19. `users` → `notifications` (One-to-Many)

Every push notification sent to a user is also mirrored as a row in `notifications`, linked by `user_id`. This guarantees the user can see all past alerts in-app even if the push notification was missed. The `is_read` flag tracks which alerts have been viewed.

---

## Entity Summary Table

| Entity | Rows represent | Key relationships |
|---|---|---|
| `users` | One account per person; role gates access | Root of almost every other table |
| `driver_profiles` | Extended data for driver-role users | 1-to-1 with `users` |
| `vehicles` | Registered bikes, cars, buses, trucks, industrial | Owned by a user; used in rides and quoted in jobs |
| `documents` | Uploaded identity and vehicle files | Belong to a user and optionally a vehicle |
| `rides` | A single bike/car trip from request to completion | Links rider, driver, vehicle; has location trail |
| `ride_locations` | GPS breadcrumbs during an active ride | Many-to-1 with `rides` |
| `rental_jobs` | A business's request for a heavy vehicle | Posted by business; receives quotes |
| `quotes` | An owner's price offer for a rental job | Links job, owner, vehicle |
| `bookings` | The confirmed agreement after a quote is accepted | 1-to-1 with job and quote |
| `payments` | Financial records for rides and bookings | Links to ride or booking; tracks status and fees |
| `ratings` | Post-completion mutual reviews | Links from/to users; references ride or booking |
| `notifications` | In-app copy of every push message | Belongs to a user |

---

*This ERD is derived from the MiMu_TRD.md database design section. Authored by MD Habibullah Mahmud, November 2026.*
