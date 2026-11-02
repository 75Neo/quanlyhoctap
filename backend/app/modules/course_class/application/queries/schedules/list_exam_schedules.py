"""Simple operations for exam schedule."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.exam_schedule import ExamSchedule
from app.modules.course_class.domain.repositories.exam_schedule_repository import (
    ExamScheduleRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListExamSchedules:
    page: int
    limit: int


class ListExamSchedulesHandler:
    def __init__(self, repository: ExamScheduleRepository) -> None:
        self.repository = repository

    def handle(self, query: ListExamSchedules) -> Page[ExamSchedule]:
        return Page(
            items=self.repository.list_page(query.page, query.limit),
            total=self.repository.count(),
        )
