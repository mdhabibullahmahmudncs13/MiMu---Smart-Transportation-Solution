import asyncio
import base64
import hashlib
import html
import os
import secrets
from typing import Awaitable, Callable, Optional
from urllib.parse import parse_qs, urlencode, urlparse

import flet as ft
from flet.auth.providers import GoogleOAuthProvider
import httpx

from api_client import api

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
GOOGLE_REDIRECT_URL = os.getenv(
    "GOOGLE_REDIRECT_URL",
    "http://localhost:8550/oauth/google",
)

_GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
_GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
_OAUTH_TIMEOUT_SECONDS = 180.0

_active_oauth_task: Optional[asyncio.Task] = None


def _pkce_pair() -> tuple[str, str]:
    """Generate a PKCE code_verifier and S256 code_challenge."""
    verifier = secrets.token_urlsafe(48)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def _build_auth_url(state: str, code_challenge: str) -> str:
    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URL,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",
        "prompt": "select_account",
    }
    return f"{_GOOGLE_AUTH_ENDPOINT}?{urlencode(params)}"


def _html_response(status_line: str, title: str, message: str) -> bytes:
    body = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title>"
        "<style>body{font-family:sans-serif;text-align:center;padding:48px 20px;color:#222}"
        "h2{margin-bottom:8px}p{color:#666}</style></head><body>"
        f"<h2>{html.escape(title)}</h2><p>{html.escape(message)}</p>"
        "<script>try{window.close();}catch(e){}</script></body></html>"
    ).encode("utf-8")
    headers = (
        f"HTTP/1.1 {status_line}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n\r\n"
    ).encode("ascii")
    return headers + body


async def _wait_for_loopback_code(expected_state: str, timeout: float = _OAUTH_TIMEOUT_SECONDS) -> str:
    """Run a temporary loopback HTTP server to capture Google's OAuth redirect code."""
    parsed = urlparse(GOOGLE_REDIRECT_URL)
    port = parsed.port or 8550
    expected_path = parsed.path or "/oauth/google"

    loop = asyncio.get_running_loop()
    result_future: asyncio.Future[str] = loop.create_future()

    async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        try:
            raw = await asyncio.wait_for(reader.read(4096), timeout=5.0)
            first_line = raw.decode("utf-8", errors="replace").split("\r\n", 1)[0]
            parts = first_line.split(" ")
            target = parts[1] if len(parts) >= 2 else "/"
            req_url = urlparse(target)

            if req_url.path != expected_path:
                writer.write(_html_response("404 Not Found", "Not Found", "Invalid OAuth callback path."))
                await writer.drain()
                return

            qs = parse_qs(req_url.query)
            error = qs.get("error", [None])[0]
            state = qs.get("state", [None])[0]
            code = qs.get("code", [None])[0]

            if error:
                desc = qs.get("error_description", [error])[0]
                writer.write(_html_response("400 Bad Request", "Sign-In Cancelled", desc))
                await writer.drain()
                if not result_future.done():
                    result_future.set_exception(RuntimeError(f"Google sign-in failed: {desc}"))
                return

            if not state or state != expected_state or not code:
                writer.write(_html_response("400 Bad Request", "Invalid Callback", "Missing or invalid OAuth state/code."))
                await writer.drain()
                if not result_future.done():
                    result_future.set_exception(RuntimeError("Invalid Google OAuth callback parameters."))
                return

            writer.write(
                _html_response(
                    "200 OK",
                    "Signed in to MiMu",
                    "Authentication complete. You can return to the MiMu app now.",
                )
            )
            await writer.drain()
            if not result_future.done():
                result_future.set_result(code)
        except Exception as exc:
            if not result_future.done():
                result_future.set_exception(exc)
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    bind_host = parsed.hostname or "127.0.0.1"
    server = await asyncio.start_server(handle_client, bind_host, port, reuse_address=True)
    try:
        return await asyncio.wait_for(result_future, timeout=timeout)
    finally:
        server.close()
        await server.wait_closed()


async def _exchange_code_for_tokens(code: str, code_verifier: str) -> dict:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            _GOOGLE_TOKEN_ENDPOINT,
            data={
                "code": code,
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "redirect_uri": GOOGLE_REDIRECT_URL,
                "grant_type": "authorization_code",
                "code_verifier": code_verifier,
            },
        )
    if resp.is_error:
        detail = resp.text
        try:
            err_json = resp.json()
            detail = err_json.get("error_description") or err_json.get("error") or detail
        except Exception:
            pass
        raise RuntimeError(f"Google token exchange failed: {detail}")
    return resp.json()


async def start_google_oauth(
    page: ft.Page,
    role: str,
    on_success: Callable[[dict], None],
    on_error: Callable[[str], None],
    on_finish: Optional[Callable[[], None]] = None,
) -> None:
    """Authenticate with Google across Flet web, desktop, and Android APK."""
    global _active_oauth_task

    if not GOOGLE_CLIENT_ID:
        if on_finish:
            on_finish()
        on_error("GOOGLE_CLIENT_ID is not configured.")
        return

    # Flet web server mode supports page.login() natively via /oauth_callback
    if getattr(page, "web", False):
        async def _on_web_login(ev: ft.LoginEvent):
            try:
                if ev.error:
                    on_error(f"Google sign-in cancelled or failed: {ev.error}")
                    return
                google_access_token = page.auth.token.access_token
                user = await api.google_auth(access_token=google_access_token, role=role)
                on_success(user)
            except Exception as ex:
                on_error(str(ex))
            finally:
                if on_finish:
                    on_finish()

        provider = GoogleOAuthProvider(
            client_id=GOOGLE_CLIENT_ID,
            client_secret=GOOGLE_CLIENT_SECRET,
            redirect_url=GOOGLE_REDIRECT_URL,
        )
        page.on_login = _on_web_login
        page.login(provider)
        return

    # Native Android / Desktop (FletSocketServer) cannot run page.login(), so use
    # a local loopback OAuth PKCE server + browser launch_url().
    if _active_oauth_task and not _active_oauth_task.done():
        _active_oauth_task.cancel()
        try:
            await _active_oauth_task
        except asyncio.CancelledError:
            pass

    async def _run_loopback():
        state = secrets.token_urlsafe(24)
        code_verifier, code_challenge = _pkce_pair()
        auth_url = _build_auth_url(state, code_challenge)

        code_task = asyncio.create_task(_wait_for_loopback_code(state))
        await asyncio.sleep(0.05)  # Ensure loopback socket is bound before opening browser
        page.launch_url(auth_url)

        code = await code_task
        tokens = await _exchange_code_for_tokens(code, code_verifier)
        user = await api.google_auth(
            access_token=tokens.get("access_token"),
            id_token=tokens.get("id_token"),
            role=role,
        )
        on_success(user)

    _active_oauth_task = asyncio.create_task(_run_loopback())
    try:
        await _active_oauth_task
    except asyncio.CancelledError:
        pass
    except asyncio.TimeoutError:
        on_error("Google sign-in timed out. Please try again.")
    except Exception as ex:
        on_error(str(ex))
    finally:
        if on_finish:
            on_finish()
