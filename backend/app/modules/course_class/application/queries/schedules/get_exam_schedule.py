"""Simple operations for exam schedule."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.course_class.domain.entities.exam_schedule import ExamSchedule
from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetExamSchedule:
    key: tuple[str, ...]


class GetExamScheduleHandler:
    def __init__(self, repository: ExamScheduleRepository) -> None:
        self.repository = repository

    def handle(self, query: GetExamSchedule) -> Result[ExamSchedule, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Exam Schedule"))
        )
