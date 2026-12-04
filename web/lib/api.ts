export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface User {
  id: number;
  name: string;
  phone: string;
  email: string;
  role: "rider" | "driver" | "owner" | "business" | "admin";
  is_active: boolean;
  created_at: string;
}

export interface RentalJob {
  id: number;
  business_id: number;
  vehicle_type: "bus" | "truck" | "industrial";
  route_or_site: string;
  start_date: string;
  details?: string;
  status: "open" | "quoted" | "confirmed" | "in_progress" | "completed" | "cancelled";
  created_at: string;
  quote_count?: number;
}

export interface Quote {
  id: number;
  job_id: number;
  owner_id: number;
  vehicle_id: number;
  price: number;
  status: "pending" | "accepted" | "declined";
  created_at: string;
  owner_name?: string;
  vehicle_plate?: string;
}

export interface Booking {
  id: number;
  job_id: number;
  quote_id: number;
  status: "pending" | "confirmed" | "in_progress" | "completed" | "cancelled";
  started_at?: string;
  completed_at?: string;
  delivery_proof?: string;
  created_at: string;
  job?: RentalJob;
  price?: number;
}

export interface DocumentVerification {
  id: number;
  user_id: number;
  vehicle_id?: number;
  doc_type: string;
  status: "pending" | "approved" | "rejected";
  reject_reason?: string;
  created_at: string;
}

export interface AdminReport {
  total_users: number;
  total_drivers: number;
  active_drivers_online: number;
  total_rides_completed: number;
  total_rental_bookings_completed: number;
  total_platform_fees: number;
  average_platform_rating: number;
}

export interface Payment {
  id: number;
  booking_id?: number;
  ride_id?: number;
  amount: number;
  type: "ride_fare" | "rental_advance" | "rental_balance";
  method: string;
  status: "pending" | "held" | "released" | "refunded" | "failed";
  platform_fee: number;
  payout_amount: number;
  checkout_token?: string;
  created_at: string;
}

class ApiClient {
  private token: string | null = null;

  constructor() {
    if (typeof window !== "undefined") {
      this.token = localStorage.getItem("mimu_token");
    }
  }

  setToken(token: string | null) {
    this.token = token;
    if (typeof window !== "undefined") {
      if (token) {
        localStorage.setItem("mimu_token", token);
      } else {
        localStorage.removeItem("mimu_token");
      }
    }
  }

  getToken(): string | null {
    if (!this.token && typeof window !== "undefined") {
      this.token = localStorage.getItem("mimu_token");
    }
    return this.token;
  }

  async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const url = `${API_BASE_URL}${path}`;
    const headers = new Headers(options.headers || {});

    if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
      headers.set("Content-Type", "application/json");
    }

    const token = this.getToken();
    if (token) {
      headers.set("Authorization", `Bearer ${token}`);
    }

    const response = await fetch(url, { ...options, headers });

    if (!response.ok) {
      let errorMessage = `HTTP ${response.status}`;
      try {
        const errorData = await response.json();
        errorMessage = errorData.detail || errorData.message || errorMessage;
      } catch {
        // use fallback status
      }
      throw new Error(errorMessage);
    }

    return response.json();
  }

  // Auth
  async login(credentials: { email: string; password: string }) {
    const data = await this.request<{
      access_token: string;
      refresh_token: string;
      token_type: string;
    }>("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify(credentials),
    });
    this.setToken(data.access_token);
    return data;
  }

  async googleAuth(payload: { id_token: string; role?: string }) {
    const data = await this.request<{
      access_token: string;
      refresh_token: string;
      token_type: string;
      is_new_user: boolean;
      user: User;
    }>("/api/v1/auth/google", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    this.setToken(data.access_token);
    return data;
  }

  async register(payload: {
    name: string;
    phone: string;
    email: string;
    password: string;
    role: string;
    license_no?: string;
  }) {
    return this.request<User>("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  async getMe() {
    return this.request<User>("/api/v1/me");
  }

  logout() {
    this.setToken(null);
  }

  // Jobs
  async createJob(payload: {
    vehicle_type: "bus" | "truck" | "industrial";
    route_or_site: string;
    start_date: string;
    details?: string;
  }) {
    return this.request<RentalJob>("/api/v1/jobs", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  async listJobs(vehicle_type?: string, status?: string) {
    let query = "";
    const params = new URLSearchParams();
    if (vehicle_type) params.set("vehicle_type", vehicle_type);
    if (status) params.set("status_filter", status);
    if (params.toString()) query = `?${params.toString()}`;
    return this.request<RentalJob[]>(`/api/v1/jobs${query}`);
  }

  async getJob(id: number) {
    return this.request<RentalJob>(`/api/v1/jobs/${id}`);
  }

  // Quotes
  async getJobQuotes(jobId: number) {
    return this.request<Quote[]>(`/api/v1/jobs/${jobId}/quotes`);
  }

  async acceptQuote(quoteId: number) {
    return this.request<Booking>(`/api/v1/quotes/${quoteId}/accept`, {
      method: "POST",
    });
  }

  // Bookings
  async listBookings() {
    return this.request<Booking[]>("/api/v1/bookings");
  }

  async getBooking(id: number) {
    return this.request<Booking>(`/api/v1/bookings/${id}`);
  }

  async confirmDelivery(bookingId: number) {
    return this.request<Booking>(`/api/v1/bookings/${bookingId}/confirm`, {
      method: "POST",
    });
  }

  // Payments
  async initiatePayment(payload: {
    amount: number;
    type: "ride_fare" | "rental_advance" | "rental_balance";
    booking_id?: number;
    ride_id?: number;
  }) {
    return this.request<Payment>("/api/v1/payments/initiate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  async confirmPayment(paymentId: number) {
    return this.request<Payment>(`/api/v1/payments/${paymentId}/confirm`, {
      method: "POST",
    });
  }

  async failPayment(paymentId: number) {
    return this.request<Payment>(`/api/v1/payments/${paymentId}/fail`, {
      method: "POST",
    });
  }

  // Admin
  async getVerificationQueue(status?: string) {
    const query = status ? `?status_filter=${status}` : "";
    return this.request<DocumentVerification[]>(`/api/v1/admin/verifications${query}`);
  }

  async approveDocument(docId: number) {
    return this.request<DocumentVerification>(`/api/v1/admin/verifications/${docId}/approve`, {
      method: "POST",
    });
  }

  async rejectDocument(docId: number, reason: string) {
    return this.request<DocumentVerification>(`/api/v1/admin/verifications/${docId}/reject`, {
      method: "POST",
      body: JSON.stringify({ reject_reason: reason }),
    });
  }

  async getAdminBookings() {
    return this.request<Booking[]>("/api/v1/admin/bookings");
  }

  async getAdminReports() {
    return this.request<AdminReport>("/api/v1/admin/reports");
  }
}

export const api = new ApiClient();
