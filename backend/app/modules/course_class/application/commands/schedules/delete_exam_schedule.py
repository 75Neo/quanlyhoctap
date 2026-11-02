"""Simple operations for exam schedule."""

from collections.abc import Callable
from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class DeleteExamSchedule:
    key: tuple[str, ...]


class DeleteExamScheduleHandler:
    def __init__(self, repository: ExamScheduleRepository) -> None:
        self.repository = repository

    def handle(self, command: DeleteExamSchedule) -> Result[None, ResourceError]:
        entity = self.repository.get_by_id(command.key[0])
        if entity is None:
            return Failure(ResourceNotFound("Exam Schedule"))
        return self._write(lambda: self.repository.remove(entity))

    def _write[V](self, callback: Callable[[], V]) -> Result[V, ResourceError]:
        try:
            return Success(callback())
        except StorageConflict:
            return Failure(
                ResourceConflict("Exam Schedule conflicts with existing data")
            )
