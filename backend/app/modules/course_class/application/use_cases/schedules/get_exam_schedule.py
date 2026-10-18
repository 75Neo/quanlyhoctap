"""Simple operations for exam schedule."""

from app.modules.course_class.domain.entities.exam_schedule import ExamSchedule
from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetExamScheduleUseCase:
    def __init__(self, repository: ExamScheduleRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[ExamSchedule, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return (
            Ok(entity) if entity is not None else Err(ResourceNotFound("Exam Schedule"))
        )
