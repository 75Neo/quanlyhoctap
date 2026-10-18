"""Simple operations for exam schedule."""

from app.modules.course_class.domain.entities.exam_schedule import ExamSchedule
from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)


class ListExamSchedulesUseCase:
    def __init__(self, repository: ExamScheduleRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[ExamSchedule], int]:
        return self.repository.list_page(page, limit), self.repository.count()
