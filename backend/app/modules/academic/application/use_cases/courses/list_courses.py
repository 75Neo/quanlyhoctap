from app.modules.academic.domain.entities import Course
from app.modules.academic.domain.enums import CourseStatus
from app.modules.academic.domain.repositories import CourseRepository


class ListCoursesUseCase:
    def __init__(self, courses: CourseRepository) -> None:
        self.courses = courses

    def execute(
        self, page: int, limit: int, status: CourseStatus | None = None
    ) -> tuple[list[Course], int]:
        status_filter = status.value if status is not None else None
        return self.courses.list_page(page, limit, status_filter), self.courses.count(
            status_filter
        )
