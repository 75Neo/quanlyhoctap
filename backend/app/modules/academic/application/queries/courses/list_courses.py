from dataclasses import dataclass

from app.modules.academic.domain.entities import Course
from app.modules.academic.domain.repositories import CourseRepository
from app.modules.academic.domain.types import CourseStatus
from app.shared.pagination import Page


@dataclass(frozen=True, slots=True)
class ListCourses:
    page: int
    limit: int
    status: CourseStatus | None = None
    search: str | None = None


class ListCoursesHandler:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def handle(self, query: ListCourses) -> Page[Course]:
        status_filter = query.status.value if query.status is not None else None
        search = (query.search or "").strip()
        search_filter = {"search": search} if search else {}
        return Page(
            items=self.courses.list_page(
                query.page, query.limit, status_filter, **search_filter
            ),
            total=self.courses.count(status_filter, **search_filter),
        )
