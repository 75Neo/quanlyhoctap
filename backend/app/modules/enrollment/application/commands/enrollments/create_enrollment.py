"""Simple operations for enrollment."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from returns.result import Failure, Result, Success

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CreateEnrollment:
    data: Mapping[str, Any]


class CreateEnrollmentHandler:
    def __init__(
        self,
        repository: EnrollmentRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(self, command: CreateEnrollment) -> Result[Enrollment, ResourceError]:
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        values["id"] = str(uuid4())
        values["registered_at"] = datetime.now(UTC)
        values.update(
            status=EnrollmentStatus.REGISTERED,
            cancelled_at=None,
            final_score=None,
            letter_grade=None,
            result=None,
        )
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        return self._write(lambda: self.repository.add(Enrollment(**values)))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(ResourceConflict("Enrollment conflicts with existing data"))
