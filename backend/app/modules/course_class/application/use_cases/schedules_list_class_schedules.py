"""Simple operations for class schedule."""

from app.modules.course_class.domain.entities.class_schedule import ClassSchedule
from app.modules.course_class.domain.repositories.class_schedule_repository import (
    ClassScheduleRepository,
)


class ListClassSchedulesUseCase:
    def __init__(self, repository: ClassScheduleRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[ClassSchedule], int]:
        return self.repository.list_page(page, limit), self.repository.count()
