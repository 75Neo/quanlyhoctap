from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CourseNotFound:
    resource: str = "Course"


@dataclass(frozen=True, slots=True)
class CourseConflict:
    message: str


type CourseError = CourseNotFound | CourseConflict
