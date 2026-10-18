from .dependencies import get_current_user, require_roles
from .router import auth_router, lecturer_router, student_router

__all__ = [
    "auth_router",
    "get_current_user",
    "lecturer_router",
    "require_roles",
    "student_router",
]
