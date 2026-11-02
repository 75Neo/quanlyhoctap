"""Simple operations for course class."""

from dataclasses import dataclass

from app.modules.course_class.domain.entities.course_class import CourseClass
from app.modules.course_class.domain.repositories.course_class_repository import (
    CourseClassRepository,
)
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListCourseClasses:
    page: int
    limit: int
    course_id: str | None = None
    semester_id: str | None = None
    status: str | None = None
    search: str | None = None


class ListCourseClassesHandler:
    def __init__(self, repository: CourseClassRepository) -> None:
        self.repository = repository

    def handle(self, query: ListCourseClasses) -> Page[CourseClass]:
        filters = {
            "course_id": query.course_id,
            "semester_id": query.semester_id,
            "status": query.status,
            "search": query.search,
        }
        if not any(value is not None for value in filters.values()):
            return Page(
                items=self.repository.list_page(query.page, query.limit),
                total=self.repository.count(),
            )
        return Page(
            items=self.repository.list_page(query.page, query.limit, **filters),
            total=self.repository.count(**filters),
        )
