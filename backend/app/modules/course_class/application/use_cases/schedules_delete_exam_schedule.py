"""Simple operations for exam schedule."""

from collections.abc import Callable

from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class DeleteExamScheduleUseCase:
    def __init__(self, repository: ExamScheduleRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        if entity is None:
            return Err(ResourceNotFound("Exam Schedule"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Ok(callback())
        except StorageConflict:
            return Err(ResourceConflict("Exam Schedule conflicts with existing data"))
