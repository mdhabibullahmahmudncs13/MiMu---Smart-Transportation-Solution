# MiMu Web Portal (Next.js)

This directory contains the Next.js 14+ frontend application providing the **Business Portal** (job posting, quote bidding review, advance escrow payments, delivery confirmation) and the **Admin Oversight Panel** (document verification queue, platform audit, financial KPI metrics).

---

## 1. Prerequisites

- **Node.js**: v18.17+ or v20+
- **Package Manager**: npm or yarn or pnpm
- **Backend API**: Ensure the FastAPI backend is running on `http://localhost:8000` (or update `.env.local`).

---

## 2. Installation & Setup

```bash
cd web
npm install
```

Configure your environment in `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 3. Running Locally

Start the local development server:
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser:
- **Landing Page**: `/`
- **Authentication**: `/login` and `/register`
- **Business Portal**: `/business`
  - Create Job: `/business/jobs/new`
  - Compare Quotes & Accept: `/business/jobs/[id]`
  - Advance Escrow Checkout: `/business/checkout/[id]`
- **Administrative Console**: `/admin`
  - Document Verification Queue (Approve / Reject)
  - Booking Audit Logs
  - Platform Analytics & Revenue KPIs

---

## 4. Production Build & Deployment

To compile for production:
```bash
npm run build
npm run start
```

### Deploying to Vercel
1. Push this repository to GitHub.
2. Link the project on [Vercel](https://vercel.com) selecting the `web` root directory.
3. Configure the `NEXT_PUBLIC_API_URL` environment variable pointing to your deployed backend (e.g. PythonAnywhere/Render).
4. Add the generated Vercel domain to `CORS_ORIGINS` in your backend `.env`.
