"""Simple operations for class schedule."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListClassSchedules:
    page: int
    limit: int
    course_class_id: str | None = None


class ListClassSchedulesHandler:
    def __init__(self, repository: ClassScheduleRepository) -> None:
        self.repository = repository

    def handle(self, query: ListClassSchedules) -> Page[ClassSchedule]:
        return Page(
            items=self.repository.list_page(
                query.page, query.limit, query.course_class_id
            ),
            total=self.repository.count(query.course_class_id),
        )
