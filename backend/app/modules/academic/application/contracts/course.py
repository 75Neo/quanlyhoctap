from dataclasses import dataclass

from app.modules.academic.domain.types import CourseStatus


@dataclass(frozen=True, slots=True)
class CreateCourseRequest:
    code: str
    name: str
    credits: int
    description: str = ""


@dataclass(frozen=True, slots=True)
class UpdateCourseRequest:
    id: str
    code: str | None = None
    name: str | None = None
    credits: int | None = None
    description: str | None = None
    status: CourseStatus | None = None
