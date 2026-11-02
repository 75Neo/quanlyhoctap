"""HTTP adapters of the notification module; only the routers are exported."""

from app.modules.notification.presentation.http.notifications.router import (
    notification_router,
)

__all__ = ["notification_router"]
