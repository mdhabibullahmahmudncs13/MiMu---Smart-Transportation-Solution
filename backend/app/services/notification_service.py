import logging
import httpx
from sqlalchemy.orm import Session
from app.config import settings
from app.models import Notification

logger = logging.getLogger(__name__)

ONESIGNAL_API_URL = "https://onesignal.com/api/v1/notifications"


async def dispatch_push_notification(user_id: int, title: str, body: str) -> bool:
    """Send an outbound push notification via OneSignal REST API (asynchronous)."""
    if not settings.ONESIGNAL_APP_ID or not settings.ONESIGNAL_API_KEY:
        logger.info(f"[SIMULATED PUSH] To User {user_id}: {title} - {body}")
        return True

    headers = {
        "Authorization": f"Basic {settings.ONESIGNAL_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "app_id": settings.ONESIGNAL_APP_ID,
        "include_aliases": {"external_id": [str(user_id)]},
        "target_channel": "push",
        "headings": {"en": title},
        "contents": {"en": body},
    }

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(ONESIGNAL_API_URL, json=payload, headers=headers)
            return response.status_code == 200
    except Exception as e:
        logger.warning(f"Failed to dispatch OneSignal push notification: {e}")
        return False


def create_in_app_notification(db: Session, user_id: int, title: str, body: str) -> Notification:
    """Write an in-app notification entry to MySQL notifications table."""
    notif = Notification(
        user_id=user_id,
        title=title,
        body=body,
        is_read=False,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif
