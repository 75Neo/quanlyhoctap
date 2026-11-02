"""HTTP adapters of the student_portal module; only the routers are exported."""

from app.modules.student_portal.presentation.http.portal.router import (
    lecturer_schedule_router,
    roster_export_router,
    student_portal_router,
)

__all__ = ["lecturer_schedule_router", "roster_export_router", "student_portal_router"]
