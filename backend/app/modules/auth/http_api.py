"""Public HTTP interface of the auth module: session, origin and role guards for routers.

Only other modules' presentation layers import from here.
"""

from app.modules.auth.presentation.http.dependencies import (
    CurrentUser,
    get_current_user,
    require_roles,
    verify_request_origin,
)

__all__ = ["CurrentUser", "get_current_user", "require_roles", "verify_request_origin"]
