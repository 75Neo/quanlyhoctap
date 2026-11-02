"""Simple operations for lecturer."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any
from uuid import UUID

from returns.result import Failure, Result, Success

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class UpdateLecturerProfile:
    key: tuple[str, ...]
    data: Mapping[str, Any]


class UpdateLecturerProfileHandler:
    def __init__(
        self,
        repository: LecturerProfileRepository,
        validate_references: Callable[[Mapping[str, Any]], str | None] | None = None,
    ) -> None:
        self.repository = repository
        self.validate_references = validate_references

    def handle(self, command: UpdateLecturerProfile) -> Result[Lecturer, ResourceError]:
        entity = self.repository.get_by_user_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Lecturer"))
        values: dict[str, Any] = {
            key: str(value) if isinstance(value, UUID) else value
            for key, value in command.data.items()
        }
        error = self.validate_references(values) if self.validate_references else None
        if error:
            return Failure(ResourceConflict(error))
        updated = replace(entity, **values)
        return self._write(lambda: self.repository.update(updated))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(ResourceConflict("Lecturer conflicts with existing data"))
