"""Typed application resources shared through FastAPI's lifespan."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Annotated, TypedDict

from fastapi import Depends, Request
from redis import Redis
from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.core.config import AppConfig
from app.modules.academic.application.contracts.operations import (
    AcademicCalendarUseCases,
    CourseUseCases,
    CurriculumUseCases,
)
from app.modules.auth.application.contracts.operations import (
    AuthUseCases,
    LecturerProfileOperations,
    StudentProfileOperations,
)
from app.modules.course_class.application.contracts.operations import (
    AttendanceOperations,
    ClassScheduleOperations,
    ClassSessionOperations,
    CourseClassOperations,
    ExamScheduleOperations,
    LessonPeriodOperations,
    RoomOperations,
    TeachingAssignmentOperations,
)
from app.modules.enrollment.application.contracts.operations import (
    EnrollmentOperations,
    RegistrationPeriodOperations,
)
from app.modules.grading.application.contracts.operations import (
    GradeComponentOperations,
    GradeOperations,
)
from app.modules.notification.application import NotificationService


@dataclass(frozen=True, slots=True)
class AppResources:
    config: AppConfig
    database_engine: Engine
    redis_client: Redis
    room_use_cases: Callable[[Session], RoomOperations]
    course_class_use_cases: Callable[[Session], CourseClassOperations]
    teaching_assignment_use_cases: Callable[[Session], TeachingAssignmentOperations]
    lesson_period_use_cases: Callable[[Session], LessonPeriodOperations]
    class_schedule_use_cases: Callable[[Session], ClassScheduleOperations]
    class_session_use_cases: Callable[[Session], ClassSessionOperations]
    exam_schedule_use_cases: Callable[[Session], ExamScheduleOperations]
    registration_period_use_cases: Callable[[Session], RegistrationPeriodOperations]
    enrollment_use_cases: Callable[[Session], EnrollmentOperations]
    attendance_use_cases: Callable[[Session], AttendanceOperations]
    grade_component_use_cases: Callable[[Session], GradeComponentOperations]
    grade_use_cases: Callable[[Session], GradeOperations]
    notification_use_cases: Callable[[Session], NotificationService]
    student_profile_use_cases: Callable[[Session], StudentProfileOperations]
    lecturer_profile_use_cases: Callable[[Session], LecturerProfileOperations]
    auth_use_cases: Callable[[Session], AuthUseCases]
    curriculum_use_cases: Callable[[Session], CurriculumUseCases]
    calendar_use_cases: Callable[[Session], AcademicCalendarUseCases]
    course_use_cases: Callable[[Session], CourseUseCases]


class LifespanState(TypedDict):
    resources: AppResources


def get_resources(request: Request) -> AppResources:
    resources = request.scope.get("state", {}).get("resources")
    if not isinstance(resources, AppResources):
        raise TypeError(
            "Expected initialized AppResources from the application lifespan"
        )
    return resources


ResourcesDependency = Annotated[AppResources, Depends(get_resources)]


def get_session(resources: ResourcesDependency) -> Iterator[Session]:
    with Session(resources.database_engine) as session:
        yield session
