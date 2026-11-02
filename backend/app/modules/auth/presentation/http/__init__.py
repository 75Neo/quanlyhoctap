"""HTTP adapters of the auth module; only the routers are exported."""

from app.modules.auth.presentation.http.profiles.router import (
    lecturer_router,
    student_router,
)
from app.modules.auth.presentation.http.recovery.router import recovery_router
from app.modules.auth.presentation.http.users.router import auth_router

__all__ = ["auth_router", "lecturer_router", "recovery_router", "student_router"]
