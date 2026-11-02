"""Typed application container shared through FastAPI's lifespan.

The container holds runtime resources and one factory per command or query
bundle. ``app.main`` wires the factories; presentation code only asks the
container for the bundle it needs, so modules never build each other.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Annotated, TypedDict

from fastapi import Depends, Request
from redis import Redis
from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.core.config import AppConfig
from app.modules.academic.application.commands import (
    AcademicCalendarCommands,
    CourseCommands,
    CurriculumCommands,
)
from app.modules.academic.application.queries import (
    AcademicCalendarQueries,
    CourseQueries,
    CurriculumQueries,
)
from app.modules.auth.application.commands import (
    AuthCommands,
    LecturerProfileCommands,
    RecoveryCommands,
    StudentProfileCommands,
)
from app.modules.auth.application.queries import (
    AuthQueries,
    LecturerProfileQueries,
    RecoveryQueries,
    StudentProfileQueries,
)
from app.modules.course_class.application.commands import (
    AttendanceCommands,
    ClassScheduleCommands,
    ClassSessionCommands,
    CourseClassCommands,
    ExamScheduleCommands,
    LessonPeriodCommands,
    RoomCommands,
    TeachingAssignmentCommands,
)
from app.modules.course_class.application.queries import (
    AttendanceQueries,
    ClassScheduleQueries,
    ClassSessionQueries,
    CourseClassQueries,
    ExamScheduleQueries,
    LessonPeriodQueries,
    RoomQueries,
    TeachingAssignmentQueries,
)
from app.modules.enrollment.application.commands import (
    EnrollmentCommands,
    RegistrationPeriodCommands,
)
from app.modules.enrollment.application.queries import (
    EnrollmentQueries,
    RegistrationPeriodQueries,
)
from app.modules.grading.application.commands import (
    GradeCommands,
    GradeComponentCommands,
    GradeImportCommands,
)
from app.modules.grading.application.queries import (
    GradeComponentQueries,
    GradeImportQueries,
    GradeQueries,
)
from app.modules.notification.application.commands import NotificationCommands
from app.modules.notification.application.queries import NotificationQueries
from app.modules.student_portal.application.queries import StudentPortalQueries


@dataclass(frozen=True, slots=True)
class AppContainer:
    config: AppConfig
    database_engine: Engine
    redis_client: Redis
    curriculum_commands: Callable[[Session], CurriculumCommands]
    curriculum_queries: Callable[[Session], CurriculumQueries]
    course_commands: Callable[[Session], CourseCommands]
    course_queries: Callable[[Session], CourseQueries]
    academic_calendar_commands: Callable[[Session], AcademicCalendarCommands]
    academic_calendar_queries: Callable[[Session], AcademicCalendarQueries]
    student_profile_commands: Callable[[Session], StudentProfileCommands]
    student_profile_queries: Callable[[Session], StudentProfileQueries]
    lecturer_profile_commands: Callable[[Session], LecturerProfileCommands]
    lecturer_profile_queries: Callable[[Session], LecturerProfileQueries]
    auth_commands: Callable[[Session], AuthCommands]
    auth_queries: Callable[[Session], AuthQueries]
    room_commands: Callable[[Session], RoomCommands]
    room_queries: Callable[[Session], RoomQueries]
    course_class_commands: Callable[[Session], CourseClassCommands]
    course_class_queries: Callable[[Session], CourseClassQueries]
    teaching_assignment_commands: Callable[[Session], TeachingAssignmentCommands]
    teaching_assignment_queries: Callable[[Session], TeachingAssignmentQueries]
    lesson_period_commands: Callable[[Session], LessonPeriodCommands]
    lesson_period_queries: Callable[[Session], LessonPeriodQueries]
    class_schedule_commands: Callable[[Session], ClassScheduleCommands]
    class_schedule_queries: Callable[[Session], ClassScheduleQueries]
    class_session_commands: Callable[[Session], ClassSessionCommands]
    class_session_queries: Callable[[Session], ClassSessionQueries]
    exam_schedule_commands: Callable[[Session], ExamScheduleCommands]
    exam_schedule_queries: Callable[[Session], ExamScheduleQueries]
    attendance_commands: Callable[[Session], AttendanceCommands]
    attendance_queries: Callable[[Session], AttendanceQueries]
    registration_period_commands: Callable[[Session], RegistrationPeriodCommands]
    registration_period_queries: Callable[[Session], RegistrationPeriodQueries]
    enrollment_commands: Callable[[Session], EnrollmentCommands]
    enrollment_queries: Callable[[Session], EnrollmentQueries]
    grade_component_commands: Callable[[Session], GradeComponentCommands]
    grade_component_queries: Callable[[Session], GradeComponentQueries]
    grade_commands: Callable[[Session], GradeCommands]
    grade_queries: Callable[[Session], GradeQueries]
    recovery_commands: Callable[[Session], RecoveryCommands]
    recovery_queries: Callable[[Session], RecoveryQueries]
    notification_commands: Callable[[Session], NotificationCommands]
    notification_queries: Callable[[Session], NotificationQueries]
    student_portal_queries: Callable[[Session], StudentPortalQueries]
    grade_import_commands: Callable[[Session], GradeImportCommands]
    grade_import_queries: Callable[[Session], GradeImportQueries]


class LifespanState(TypedDict):
    container: AppContainer


def get_container(request: Request) -> AppContainer:
    container = request.scope.get("state", {}).get("container")
    if not isinstance(container, AppContainer):
        raise TypeError(
            "Expected an initialized AppContainer from the application lifespan"
        )
    return container


ContainerDependency = Annotated[AppContainer, Depends(get_container)]


def get_session(container: ContainerDependency) -> Iterator[Session]:
    with Session(container.database_engine) as session:
        yield session


SessionDependency = Annotated[Session, Depends(get_session)]
