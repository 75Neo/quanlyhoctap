"""Simple operations for enrollment."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class UpdateEnrollment:
    key: tuple[str, ...]
    data: Mapping[str, Any]


class UpdateEnrollmentHandler:
    def __init__(
        self,
        repository: EnrollmentRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(self, command: UpdateEnrollment) -> Result[Enrollment, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Enrollment"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        if set(values) - {"registration_period_id"}:
            return Failure(
                ResourceConflict(
                    "Enrollment status and results require dedicated workflows"
                )
            )
        if entity.status.value != "REGISTERED":
            return Failure(
                ResourceConflict("Only registered enrollments can be updated")
            )
        error = (
            self.validate_references({**vars(entity), **values, "id": entity.id})
            if self.validate_references
            else None
        )
        if error:
            return Failure(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(ResourceConflict("Enrollment conflicts with existing data"))
