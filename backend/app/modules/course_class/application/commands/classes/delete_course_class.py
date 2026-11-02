"""Simple operations for course class."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteCourseClass:
    key: tuple[str, ...]


class DeleteCourseClassHandler:
    def __init__(
        self, repository: CourseClassRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def handle(self, command: DeleteCourseClass) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Course Class"))
        if entity.finalized_at is not None or self.is_referenced(command.key[0]):
            return Failure(
                ResourceConflict(
                    "Course class is finalized or referenced by other records"
                )
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Course Class conflicts with existing data")
            )
