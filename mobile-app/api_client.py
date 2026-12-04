import httpx
from typing import Optional, Dict, Any
from config import DEFAULT_API_URL, FALLBACK_API_URLS


class ApiClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or DEFAULT_API_URL
        self._allow_fallback = base_url is None and bool(FALLBACK_API_URLS)
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        self.current_user: Optional[Dict[str, Any]] = None

    def set_tokens(self, access: str, refresh: str):
        self.access_token = access
        self.refresh_token = refresh

    def clear_auth(self):
        self.access_token = None
        self.refresh_token = None
        self.current_user = None

    def get_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    async def _send_with_fallback(
        self, client: httpx.AsyncClient, method: str, path: str, **kwargs
    ) -> httpx.Response:
        candidates = [self.base_url]
        if self._allow_fallback:
            for url in FALLBACK_API_URLS:
                if url not in candidates:
                    candidates.append(url)

        last_exc: Optional[Exception] = None
        for candidate in candidates:
            try:
                resp = await client.request(method, f"{candidate}{path}", **kwargs)
                if candidate != self.base_url:
                    self.base_url = candidate
                return resp
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                last_exc = exc
        raise last_exc  # type: ignore[misc]

    async def request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        """Execute HTTP request with Bearer injection and automatic 401 token refresh."""
        headers = self.get_headers()
        if "headers" in kwargs:
            headers.update(kwargs.pop("headers"))

        timeout = httpx.Timeout(10.0, connect=2.5) if self._allow_fallback else 10.0
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await self._send_with_fallback(client, method, path, headers=headers, **kwargs)

            # Auto-refresh token if 401 and refresh_token is present
            if response.status_code == 401 and self.refresh_token and path != "/api/v1/auth/refresh":
                refreshed = await self.try_refresh_token()
                if refreshed:
                    # Retry original request with newly acquired access token
                    headers["Authorization"] = f"Bearer {self.access_token}"
                    response = await self._send_with_fallback(client, method, path, headers=headers, **kwargs)

            if response.is_error:
                error_data = {}
                try:
                    error_data = response.json()
                except Exception:
                    pass
                detail = error_data.get("detail", response.text)
                raise Exception(f"API Error ({response.status_code}): {detail}")

            return response.json() if response.content else {}

    async def try_refresh_token(self) -> bool:
        """Attempt to renew access token using stored refresh token."""
        url = f"{self.base_url}/api/v1/auth/refresh"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.post(url, json={"refresh_token": self.refresh_token})
                if res.status_code == 200:
                    data = res.json()
                    self.access_token = data["access_token"]
                    return True
        except Exception:
            pass

        self.clear_auth()
        return False

    # -------------------------------------------------------------------------
    # Auth Convenience Methods
    # -------------------------------------------------------------------------
    async def login(self, email: str, password: str) -> Dict[str, Any]:
        data = await self.request("POST", "/api/v1/auth/login", json={"email": email, "password": password})
        self.set_tokens(data["access_token"], data["refresh_token"])
        self.current_user = await self.get_profile()
        return self.current_user

    async def register(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self.request("POST", "/api/v1/auth/register", json=payload)

    async def google_auth(self, access_token: str = None, id_token: str = None, role: str = "rider") -> Dict[str, Any]:
        """Authenticate or register via Google OAuth access token (mobile) or ID token (web)."""
        payload: Dict[str, Any] = {"role": role}
        if access_token:
            payload["access_token"] = access_token
        elif id_token:
            payload["id_token"] = id_token
        data = await self.request("POST", "/api/v1/auth/google", json=payload)
        self.set_tokens(data["access_token"], data["refresh_token"])
        self.current_user = data.get("user") or await self.get_profile()
        return self.current_user

    async def get_profile(self) -> Dict[str, Any]:
        return await self.request("GET", "/api/v1/me")

    # -------------------------------------------------------------------------
    # Rides Convenience Methods
    # -------------------------------------------------------------------------
    async def request_ride(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self.request("POST", "/api/v1/rides", json=payload)

    async def get_ride(self, ride_id: int) -> Dict[str, Any]:
        return await self.request("GET", f"/api/v1/rides/{ride_id}")

    async def accept_ride(self, ride_id: int) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/rides/{ride_id}/accept")

    async def start_ride(self, ride_id: int) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/rides/{ride_id}/start")

    async def post_ride_location(self, ride_id: int, lat: float, lng: float) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/rides/{ride_id}/location", json={"lat": lat, "lng": lng})

    async def complete_ride(self, ride_id: int) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/rides/{ride_id}/complete")

    # -------------------------------------------------------------------------
    # Rental Convenience Methods
    # -------------------------------------------------------------------------
    async def list_open_jobs(self) -> list:
        return await self.request("GET", "/api/v1/jobs")

    async def submit_quote(self, job_id: int, vehicle_id: int, price: float) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/jobs/{job_id}/quotes", json={"vehicle_id": vehicle_id, "price": price})

    async def list_bookings(self) -> list:
        return await self.request("GET", "/api/v1/bookings")

    async def start_booking(self, booking_id: int) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/bookings/{booking_id}/start")

    async def submit_delivery_proof(self, booking_id: int, proof: str) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/bookings/{booking_id}/deliver", json={"proof": proof})

    # -------------------------------------------------------------------------
    # Payments Convenience Methods
    # -------------------------------------------------------------------------
    async def initiate_payment(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self.request("POST", "/api/v1/payments/initiate", json=payload)

    async def confirm_payment(self, payment_id: int) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/payments/{payment_id}/confirm")

    async def fail_payment(self, payment_id: int) -> Dict[str, Any]:
        return await self.request("POST", f"/api/v1/payments/{payment_id}/fail")


# Global singleton instance
api = ApiClient()
