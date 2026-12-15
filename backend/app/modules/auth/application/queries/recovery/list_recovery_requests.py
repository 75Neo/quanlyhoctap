"""List recovery requests for the administrator queue."""

import logging
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.application.errors import (
    AuthenticationUnavailable,
    PermissionDenied,
    RecoveryError,
)
from app.modules.auth.application.ports import (
    RecoveryStore,
    RecoveryStoreUnavailable,
    RecoveryTicket,
)
from app.modules.auth.domain.entities.user import User
from app.modules.auth.domain.types import Role
from app.shared.pagination import Page

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ListRecoveryRequests:
    actor: User
    page: int
    limit: int
    status: str | None
    search: str | None = None


class ListRecoveryRequestsHandler:
    def __init__(self, store: RecoveryStore) -> None:
        self.store = store

    def handle(
        self, query: ListRecoveryRequests
    ) -> Result[Page[RecoveryTicket], RecoveryError]:
        if query.actor.role is not Role.ADMIN:
            return Failure(PermissionDenied())
        try:
            items, total = self.store.list_page(
                query.page, query.limit, query.status, query.search
            )
            return Success(Page(items=items, total=total))
        except RecoveryStoreUnavailable:
            return Failure(AuthenticationUnavailable())
