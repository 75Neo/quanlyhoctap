"""Simple operations for course class."""

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)


class ListCourseClassesUseCase:
    def __init__(self, repository: CourseClassRepository) -> None:
        self.repository = repository

    def execute(
        self,
        page: int,
        limit: int,
        course_id: str | None = None,
        semester_id: str | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> tuple[list[CourseClass], int]:
        filters = {
            "course_id": course_id,
            "semester_id": semester_id,
            "status": status,
            "search": search,
        }
        if not any(value is not None for value in filters.values()):
            return self.repository.list_page(page, limit), self.repository.count()
        return (
            self.repository.list_page(page, limit, **filters),
            self.repository.count(**filters),
        )
