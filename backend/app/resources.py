"""Typed application resources shared through FastAPI's lifespan."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Annotated, TypedDict

from fastapi import Depends, Request
from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.core.config import AppConfig
from app.modules.academic.application.operations import (
    AcademicCalendarUseCases,
    CourseUseCases,
    CurriculumUseCases,
)
from app.modules.auth.application.use_cases import (
    AuthenticateUseCase,
    ChangePasswordUseCase,
    CreateLecturerProfileUseCase,
    CreateStudentProfileUseCase,
    CreateUserUseCase,
    DeleteLecturerProfileUseCase,
    DeleteStudentProfileUseCase,
    GetLecturerProfileUseCase,
    GetStudentProfileUseCase,
    GetUserUseCase,
    ListLecturerProfilesUseCase,
    ListStudentProfilesUseCase,
    ListUsersUseCase,
    LoginUseCase,
    LogoutUseCase,
    ResetUserPasswordUseCase,
    UpdateLecturerProfileUseCase,
    UpdateStudentProfileUseCase,
    UpdateUserUseCase,
)
from app.modules.course_class.application.use_cases import (
    CreateCourseClassUseCase,
    CreateTeachingAssignmentUseCase,
    DeleteCourseClassUseCase,
    DeleteTeachingAssignmentUseCase,
    GetCourseClassUseCase,
    GetTeachingAssignmentUseCase,
    ListCourseClassesUseCase,
    ListTeachingAssignmentsUseCase,
    UpdateCourseClassUseCase,
    UpdateTeachingAssignmentUseCase,
)
from app.modules.course_class.application.use_cases.attendance import (
    CreateAttendanceUseCase,
    GetAttendanceUseCase,
    ListAttendanceRecordsUseCase,
    UpdateAttendanceUseCase,
)
from app.modules.course_class.application.use_cases.rooms import (
    CreateRoomUseCase,
    DeleteRoomUseCase,
    GetRoomUseCase,
    ListRoomsUseCase,
    UpdateRoomUseCase,
)
from app.modules.course_class.application.use_cases.schedules import (
    CreateClassScheduleUseCase,
    CreateClassSessionUseCase,
    CreateExamScheduleUseCase,
    CreateLessonPeriodUseCase,
    DeleteClassScheduleUseCase,
    DeleteClassSessionUseCase,
    DeleteExamScheduleUseCase,
    DeleteLessonPeriodUseCase,
    GetClassScheduleUseCase,
    GetClassSessionUseCase,
    GetExamScheduleUseCase,
    GetLessonPeriodUseCase,
    ListClassSchedulesUseCase,
    ListClassSessionsUseCase,
    ListExamSchedulesUseCase,
    ListLessonPeriodsUseCase,
    UpdateClassScheduleUseCase,
    UpdateClassSessionUseCase,
    UpdateExamScheduleUseCase,
    UpdateLessonPeriodUseCase,
)
from app.modules.enrollment.application.use_cases import (
    CancelCourseRegistrationUseCase,
    CreateEnrollmentUseCase,
    DeleteEnrollmentUseCase,
    GetEnrollmentUseCase,
    ListEnrollmentsUseCase,
    RegisterCourseClassUseCase,
    UpdateEnrollmentUseCase,
)
from app.modules.enrollment.application.use_cases.periods import (
    CloseRegistrationPeriodUseCase,
    CreateRegistrationPeriodUseCase,
    DeleteRegistrationPeriodUseCase,
    GetRegistrationPeriodUseCase,
    ListRegistrationPeriodsUseCase,
    OpenRegistrationPeriodUseCase,
    UpdateRegistrationPeriodUseCase,
)
from app.modules.grading.application.use_cases import (
    CreateGradeComponentUseCase,
    CreateGradeUseCase,
    DeleteGradeComponentUseCase,
    DeleteGradeUseCase,
    FinalizeGradesUseCase,
    GetGradeComponentUseCase,
    GetGradeUseCase,
    ListGradeComponentsUseCase,
    ListGradesUseCase,
    UpdateGradeComponentUseCase,
    UpdateGradeUseCase,
)


@dataclass(frozen=True, slots=True)
class RoomOperations:
    create: CreateRoomUseCase
    get: GetRoomUseCase
    list_page: ListRoomsUseCase
    update: UpdateRoomUseCase
    delete: DeleteRoomUseCase


@dataclass(frozen=True, slots=True)
class CourseClassOperations:
    create: CreateCourseClassUseCase
    get: GetCourseClassUseCase
    list_page: ListCourseClassesUseCase
    update: UpdateCourseClassUseCase
    delete: DeleteCourseClassUseCase


@dataclass(frozen=True, slots=True)
class TeachingAssignmentOperations:
    create: CreateTeachingAssignmentUseCase
    get: GetTeachingAssignmentUseCase
    list_page: ListTeachingAssignmentsUseCase
    update: UpdateTeachingAssignmentUseCase
    delete: DeleteTeachingAssignmentUseCase


@dataclass(frozen=True, slots=True)
class LessonPeriodOperations:
    create: CreateLessonPeriodUseCase
    get: GetLessonPeriodUseCase
    list_page: ListLessonPeriodsUseCase
    update: UpdateLessonPeriodUseCase
    delete: DeleteLessonPeriodUseCase


@dataclass(frozen=True, slots=True)
class ClassScheduleOperations:
    create: CreateClassScheduleUseCase
    get: GetClassScheduleUseCase
    list_page: ListClassSchedulesUseCase
    update: UpdateClassScheduleUseCase
    delete: DeleteClassScheduleUseCase


@dataclass(frozen=True, slots=True)
class ClassSessionOperations:
    create: CreateClassSessionUseCase
    get: GetClassSessionUseCase
    list_page: ListClassSessionsUseCase
    update: UpdateClassSessionUseCase
    delete: DeleteClassSessionUseCase


@dataclass(frozen=True, slots=True)
class ExamScheduleOperations:
    create: CreateExamScheduleUseCase
    get: GetExamScheduleUseCase
    list_page: ListExamSchedulesUseCase
    update: UpdateExamScheduleUseCase
    delete: DeleteExamScheduleUseCase


@dataclass(frozen=True, slots=True)
class RegistrationPeriodOperations:
    create: CreateRegistrationPeriodUseCase
    get: GetRegistrationPeriodUseCase
    list_page: ListRegistrationPeriodsUseCase
    update: UpdateRegistrationPeriodUseCase
    delete: DeleteRegistrationPeriodUseCase
    open: OpenRegistrationPeriodUseCase
    close: CloseRegistrationPeriodUseCase


@dataclass(frozen=True, slots=True)
class EnrollmentOperations:
    create: CreateEnrollmentUseCase
    get: GetEnrollmentUseCase
    list_page: ListEnrollmentsUseCase
    update: UpdateEnrollmentUseCase
    delete: DeleteEnrollmentUseCase
    register: RegisterCourseClassUseCase
    cancel: CancelCourseRegistrationUseCase


@dataclass(frozen=True, slots=True)
class AttendanceOperations:
    create: CreateAttendanceUseCase
    get: GetAttendanceUseCase
    list_page: ListAttendanceRecordsUseCase
    update: UpdateAttendanceUseCase


@dataclass(frozen=True, slots=True)
class GradeComponentOperations:
    create: CreateGradeComponentUseCase
    get: GetGradeComponentUseCase
    list_page: ListGradeComponentsUseCase
    update: UpdateGradeComponentUseCase
    delete: DeleteGradeComponentUseCase


@dataclass(frozen=True, slots=True)
class GradeOperations:
    create: CreateGradeUseCase
    get: GetGradeUseCase
    list_page: ListGradesUseCase
    update: UpdateGradeUseCase
    delete: DeleteGradeUseCase
    finalize: FinalizeGradesUseCase


@dataclass(frozen=True, slots=True)
class StudentProfileOperations:
    create: CreateStudentProfileUseCase
    get: GetStudentProfileUseCase
    list_page: ListStudentProfilesUseCase
    update: UpdateStudentProfileUseCase
    delete: DeleteStudentProfileUseCase


@dataclass(frozen=True, slots=True)
class LecturerProfileOperations:
    create: CreateLecturerProfileUseCase
    get: GetLecturerProfileUseCase
    list_page: ListLecturerProfilesUseCase
    update: UpdateLecturerProfileUseCase
    delete: DeleteLecturerProfileUseCase


@dataclass(frozen=True, slots=True)
class AuthUseCases:
    login: LoginUseCase
    authenticate: AuthenticateUseCase
    change_password: ChangePasswordUseCase
    create_user: CreateUserUseCase
    get_user: GetUserUseCase
    list_users: ListUsersUseCase
    logout: LogoutUseCase
    reset_user_password: ResetUserPasswordUseCase
    update_user: UpdateUserUseCase


@dataclass(frozen=True, slots=True)
class AppResources:
    config: AppConfig
    database_engine: Engine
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
