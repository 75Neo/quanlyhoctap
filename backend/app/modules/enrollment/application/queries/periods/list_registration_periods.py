"""Simple operations for registration period."""

from dataclasses import dataclass

from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.modules.enrollment.domain.types import RegistrationPeriodStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListRegistrationPeriods:
    page: int
    limit: int
    semester_id: str | None = None
    status: RegistrationPeriodStatus | None = None
    search: str | None = None


class ListRegistrationPeriodsHandler:
    def __init__(self, repository: RegistrationPeriodRepository) -> None:
        self.repository = repository

    def handle(self, query: ListRegistrationPeriods) -> Page[RegistrationPeriod]:
        filters = (query.semester_id, query.status, query.search)
        return Page(
            items=self.repository.list_page(query.page, query.limit, *filters),
            total=self.repository.count(*filters),
        )
