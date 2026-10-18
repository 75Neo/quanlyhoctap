"""Simple operations for course class."""

from collections.abc import Callable

from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteCourseClassUseCase:
    def __init__(
        self, repository: CourseClassRepository, is_referenced: Callable[[str], bool]
    ) -> None:
        self.repository = repository
        self.is_referenced = is_referenced

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Course Class"))
        if entity.finalized_at is not None or self.is_referenced(key[0]):
            return Err(
                ResourceConflict(
                    "Course class is finalized or referenced by other records"
                )
            )
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Course Class conflicts with existing data"))
