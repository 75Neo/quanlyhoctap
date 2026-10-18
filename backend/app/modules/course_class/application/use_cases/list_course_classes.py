"""Simple operations for course class."""

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)


class ListCourseClassesUseCase:
    def __init__(self, repository: CourseClassRepository) -> None:
        self.repository = repository

    def execute(self, page: int, limit: int) -> tuple[list[CourseClass], int]:
        return self.repository.list_page(page, limit), self.repository.count()
