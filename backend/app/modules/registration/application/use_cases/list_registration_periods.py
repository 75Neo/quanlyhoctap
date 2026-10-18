"""Simple operations for registration period."""

from app.modules.registration.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.registration.domain.repositories.registration_period_repository import (
    RegistrationPeriodRepository,
)


class ListRegistrationPeriodsUseCase:
    def __init__(self, repository: RegistrationPeriodRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[RegistrationPeriod], int]:
        return self.repository.list_page(page, limit), self.repository.count()
