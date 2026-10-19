from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CalendarNotFound:
    resource: str


@dataclass(frozen=True, slots=True)
class CalendarConflict:
    message: str


type CalendarError = CalendarNotFound | CalendarConflict


@dataclass(frozen=True, slots=True)
class CourseNotFound:
    resource: str = "Course"


@dataclass(frozen=True, slots=True)
class CourseConflict:
    message: str


type CourseError = CourseNotFound | CourseConflict


@dataclass(frozen=True, slots=True)
class CurriculumCodeAlreadyExists:
    pass


@dataclass(frozen=True, slots=True)
class CurriculumNotFound:
    resource: str = "Curriculum"


@dataclass(frozen=True, slots=True)
class CurriculumConflict:
    message: str


type CurriculumError = (
    CurriculumCodeAlreadyExists | CurriculumNotFound | CurriculumConflict
)
