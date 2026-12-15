from typing import Protocol

from app.modules.enrollment.domain.entities.registration_period import (
    RegistrationPeriod,
)
from app.modules.enrollment.domain.types import RegistrationPeriodStatus


class RegistrationPeriodRepository(Protocol):
    def get_by_id(self, id: str) -> RegistrationPeriod | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        semester_id: str | None = None,
        status: RegistrationPeriodStatus | None = None,
        search: str | None = None,
    ) -> list[RegistrationPeriod]: ...
    def count(
        self,
        semester_id: str | None = None,
        status: RegistrationPeriodStatus | None = None,
        search: str | None = None,
    ) -> int: ...
    def add(self, entity: RegistrationPeriod) -> RegistrationPeriod: ...
    def update(self, entity: RegistrationPeriod) -> RegistrationPeriod: ...
    def remove(self, entity: RegistrationPeriod) -> None: ...
