"""Re-export APIRouter from modules.

This module simply re-export routers from all modules.
"""

from app.modules.auth import auth_router

__all__ = ["auth_router"]
