import os

# API configuration
# If MIMU_API_URL is set, use it verbatim; otherwise try local loopback first
# (desktop and physical devices via `adb reverse tcp:8003 tcp:8003`), then Android
# emulator host loopback (10.0.2.2).
EXPLICIT_API_URL = os.getenv("MIMU_API_URL")
DEFAULT_API_URL = EXPLICIT_API_URL or "http://127.0.0.1:8003"
DESKTOP_API_URL = "http://127.0.0.1:8003"
FALLBACK_API_URLS = (
    []
    if EXPLICIT_API_URL
    else [
        "http://127.0.0.1:8003",
        "http://10.0.2.2:8003",
        "http://127.0.0.1:8001",
        "http://10.0.2.2:8001",
    ]
)

# Application Metadata
APP_TITLE = "MiMu"
APP_SUBTITLE = "Smart Transportation Solution"
DEFAULT_COMMISSION_LABEL = "10% Platform Commission"
DEFAULT_POLLING_INTERVAL_SECONDS = 4
