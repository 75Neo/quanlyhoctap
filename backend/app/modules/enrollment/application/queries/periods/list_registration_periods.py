"""Simple operations for registration period."""

from dataclasses import dataclass

from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListRegistrationPeriods:
    page: int
    limit: int


class ListRegistrationPeriodsHandler:
    def __init__(self, repository: RegistrationPeriodRepository) -> None:
        self.repository = repository

    def handle(self, query: ListRegistrationPeriods) -> Page[RegistrationPeriod]:
        return Page(
            items=self.repository.list_page(query.page, query.limit),
            total=self.repository.count(),
        )
