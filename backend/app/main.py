"""Composition root for the FastAPI application and its runtime resources."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import Session
from starlette.concurrency import run_in_threadpool
from starlette.middleware.cors import CORSMiddleware

from app.core.config import AppConfig, app_config
from app.core.database import create_database_engine
from app.core.redis import create_redis_client
from app.modules.academic.bootstrap import (
    build_calendar_use_cases,
    build_course_use_cases,
    build_curriculum_use_cases,
)
from app.modules.academic.presentation.http import (
    academic_year_router,
    course_router,
    curriculum_router,
    semester_router,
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
from app.modules.auth.infrastructure.persistence.repositories import (
    SqlModelUserRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_lecturer_profile_repository import (
    SqlModelLecturerProfileRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_student_profile_repository import (
    SqlModelStudentProfileRepository,
)
from app.modules.auth.infrastructure.reference_validation import (
    can_change_user_role,
    validate_lecturer,
    validate_student,
)
from app.modules.auth.infrastructure.security import Argon2PasswordService
from app.modules.auth.infrastructure.sessions import RedisSessionStore
from app.modules.auth.presentation.http import (
    auth_router,
    lecturer_router,
    student_router,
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
from app.modules.course_class.infrastructure.attendance_dependency_queries import (
    SqlModelAttendanceDependencies,
)
from app.modules.course_class.infrastructure.attendance_validation import (
    lecturer_teaches_session,
    validate_attendance,
)
from app.modules.course_class.infrastructure.dependency_queries import (
    SqlModelCourseClassDependencies,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_attendance_repository import (
    SqlModelAttendanceRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_class_schedule_repository import (
    SqlModelClassScheduleRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_class_session_repository import (
    SqlModelClassSessionRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_exam_schedule_repository import (
    SqlModelExamScheduleRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_lesson_period_repository import (
    SqlModelLessonPeriodRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_room_repository import (
    SqlModelRoomRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_teaching_assignment_repository import (
    SqlModelTeachingAssignmentRepository,
)
from app.modules.course_class.infrastructure.reference_validation import (
    validate_course_class,
    validate_teaching_assignment,
)
from app.modules.course_class.infrastructure.room_validation import validate_room_update
from app.modules.course_class.infrastructure.schedule_dependency_queries import (
    SqlModelScheduleDependencies,
)
from app.modules.course_class.infrastructure.schedule_validation import (
    validate_class_schedule,
    validate_class_session,
    validate_exam_schedule,
    validate_lesson_period,
)
from app.modules.course_class.presentation.http import (
    course_class_router,
    teaching_assignment_router,
)
from app.modules.course_class.presentation.http.attendance import attendance_router
from app.modules.course_class.presentation.http.rooms import room_router
from app.modules.course_class.presentation.http.schedules import (
    class_schedule_router,
    class_session_router,
    exam_schedule_router,
    lesson_period_router,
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
from app.modules.enrollment.infrastructure.dependency_queries import (
    SqlModelEnrollmentDependencies,
)
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_enrollment_repository import (
    SqlModelEnrollmentRepository,
)
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_registration_period_repository import (
    SqlModelRegistrationPeriodRepository,
)
from app.modules.enrollment.infrastructure.reference_validation import (
    can_cancel_enrollment,
    validate_enrollment,
)
from app.modules.enrollment.infrastructure.registration_validation import (
    validate_registration_period,
)
from app.modules.enrollment.presentation.http import (
    enrollment_router,
    student_enrollment_router,
)
from app.modules.enrollment.presentation.http.periods import registration_period_router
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
from app.modules.grading.infrastructure.default_components import (
    remove_class_components,
    stage_default_components,
)
from app.modules.grading.infrastructure.dependency_queries import (
    SqlModelGradingDependencies,
)
from app.modules.grading.infrastructure.grade_finalization import (
    SqlModelGradeFinalizationGateway,
)
from app.modules.grading.infrastructure.persistence.repositories.sqlmodel_grade_component_repository import (
    SqlModelGradeComponentRepository,
)
from app.modules.grading.infrastructure.persistence.repositories.sqlmodel_grade_repository import (
    SqlModelGradeRepository,
)
from app.modules.grading.infrastructure.reference_validation import (
    lecturer_can_read_grade,
    validate_grade,
    validate_grade_component,
)
from app.modules.grading.presentation.http import grade_component_router, grade_router
from app.resources import (
    AppResources,
    AttendanceOperations,
    AuthUseCases,
    ClassScheduleOperations,
    ClassSessionOperations,
    CourseClassOperations,
    EnrollmentOperations,
    ExamScheduleOperations,
    GradeComponentOperations,
    GradeOperations,
    LecturerProfileOperations,
    LessonPeriodOperations,
    LifespanState,
    RegistrationPeriodOperations,
    RoomOperations,
    StudentProfileOperations,
    TeachingAssignmentOperations,
)


def build_room_use_cases(session: Session) -> RoomOperations:
    repository = SqlModelRoomRepository(session)
    schedule = SqlModelScheduleDependencies(session)
    return RoomOperations(
        create=CreateRoomUseCase(repository),
        get=GetRoomUseCase(repository),
        list_page=ListRoomsUseCase(repository),
        update=UpdateRoomUseCase(
            repository, lambda values: validate_room_update(session, values)
        ),
        delete=DeleteRoomUseCase(repository, schedule.has_room),
    )


def build_course_class_use_cases(session: Session) -> CourseClassOperations:
    repository = SqlModelCourseClassRepository(
        session,
        stage_defaults=stage_default_components,
        remove_components=remove_class_components,
    )
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return CourseClassOperations(
        create=CreateCourseClassUseCase(
            repository, lambda values: validate_course_class(session, values)
        ),
        get=GetCourseClassUseCase(repository),
        list_page=ListCourseClassesUseCase(repository),
        update=UpdateCourseClassUseCase(
            repository, lambda values: validate_course_class(session, values)
        ),
        delete=DeleteCourseClassUseCase(
            repository,
            lambda id: (
                classes.has_teaching_assignments(id)
                or schedule.has_course_class(id)
                or enrollments.has_course_class(id)
            ),
        ),
    )


def build_teaching_assignment_use_cases(
    session: Session,
) -> TeachingAssignmentOperations:
    repository = SqlModelTeachingAssignmentRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    grading = SqlModelGradingDependencies(session)
    return TeachingAssignmentOperations(
        create=CreateTeachingAssignmentUseCase(
            repository, lambda values: validate_teaching_assignment(session, values)
        ),
        get=GetTeachingAssignmentUseCase(repository),
        list_page=ListTeachingAssignmentsUseCase(repository),
        update=UpdateTeachingAssignmentUseCase(
            repository, lambda values: validate_teaching_assignment(session, values)
        ),
        delete=DeleteTeachingAssignmentUseCase(
            repository,
            lambda course_class_id, lecturer_id: (
                classes.is_finalized(course_class_id)
                or schedule.has_course_class_lecturer_session(
                    course_class_id, lecturer_id
                )
                or grading.has_lecturer_grades_for_enrollments(
                    lecturer_id, enrollments.ids_for_class(course_class_id)
                )
            ),
        ),
    )


def build_lesson_period_use_cases(session: Session) -> LessonPeriodOperations:
    repository = SqlModelLessonPeriodRepository(session)
    return LessonPeriodOperations(
        create=CreateLessonPeriodUseCase(
            repository, lambda values: validate_lesson_period(session, values)
        ),
        get=GetLessonPeriodUseCase(repository),
        list_page=ListLessonPeriodsUseCase(repository),
        update=UpdateLessonPeriodUseCase(
            repository, lambda values: validate_lesson_period(session, values)
        ),
        delete=DeleteLessonPeriodUseCase(repository),
    )


def build_class_schedule_use_cases(session: Session) -> ClassScheduleOperations:
    repository = SqlModelClassScheduleRepository(session)
    schedule = SqlModelScheduleDependencies(session)
    return ClassScheduleOperations(
        create=CreateClassScheduleUseCase(
            repository, lambda values: validate_class_schedule(session, values)
        ),
        get=GetClassScheduleUseCase(repository),
        list_page=ListClassSchedulesUseCase(repository),
        update=UpdateClassScheduleUseCase(
            repository, lambda values: validate_class_schedule(session, values)
        ),
        delete=DeleteClassScheduleUseCase(repository, schedule.has_class_schedule),
    )


def build_class_session_use_cases(session: Session) -> ClassSessionOperations:
    repository = SqlModelClassSessionRepository(session)
    attendance = SqlModelAttendanceDependencies(session)
    return ClassSessionOperations(
        create=CreateClassSessionUseCase(
            repository, lambda values: validate_class_session(session, values)
        ),
        get=GetClassSessionUseCase(repository),
        list_page=ListClassSessionsUseCase(repository),
        update=UpdateClassSessionUseCase(
            repository, lambda values: validate_class_session(session, values)
        ),
        delete=DeleteClassSessionUseCase(repository, attendance.has_session),
    )


def build_exam_schedule_use_cases(session: Session) -> ExamScheduleOperations:
    repository = SqlModelExamScheduleRepository(session)
    return ExamScheduleOperations(
        create=CreateExamScheduleUseCase(
            repository, lambda values: validate_exam_schedule(session, values)
        ),
        get=GetExamScheduleUseCase(repository),
        list_page=ListExamSchedulesUseCase(repository),
        update=UpdateExamScheduleUseCase(
            repository, lambda values: validate_exam_schedule(session, values)
        ),
        delete=DeleteExamScheduleUseCase(repository),
    )


def build_registration_period_use_cases(
    session: Session,
) -> RegistrationPeriodOperations:
    repository = SqlModelRegistrationPeriodRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return RegistrationPeriodOperations(
        create=CreateRegistrationPeriodUseCase(
            repository, lambda values: validate_registration_period(session, values)
        ),
        get=GetRegistrationPeriodUseCase(repository),
        list_page=ListRegistrationPeriodsUseCase(repository),
        update=UpdateRegistrationPeriodUseCase(
            repository, lambda values: validate_registration_period(session, values)
        ),
        delete=DeleteRegistrationPeriodUseCase(
            repository, enrollments.has_registration_period
        ),
        open=OpenRegistrationPeriodUseCase(
            repository, lambda values: validate_registration_period(session, values)
        ),
        close=CloseRegistrationPeriodUseCase(repository),
    )


def build_enrollment_use_cases(session: Session) -> EnrollmentOperations:
    repository = SqlModelEnrollmentRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    attendance = SqlModelAttendanceDependencies(session)
    grading = SqlModelGradingDependencies(session)
    create = CreateEnrollmentUseCase(
        repository, lambda values: validate_enrollment(session, values)
    )
    return EnrollmentOperations(
        create=create,
        get=GetEnrollmentUseCase(repository),
        list_page=ListEnrollmentsUseCase(repository),
        update=UpdateEnrollmentUseCase(
            repository, lambda values: validate_enrollment(session, values)
        ),
        delete=DeleteEnrollmentUseCase(
            repository,
            lambda id: (
                enrollments.is_completed(id)
                or grading.has_enrollment(id)
                or attendance.has_enrollment(id)
            ),
        ),
        register=RegisterCourseClassUseCase(
            repository, create, lambda values: validate_enrollment(session, values)
        ),
        cancel=CancelCourseRegistrationUseCase(
            repository,
            lambda enrollment_id, student_id: can_cancel_enrollment(
                session, enrollment_id, student_id
            ),
        ),
    )


def build_attendance_use_cases(session: Session) -> AttendanceOperations:
    repository = SqlModelAttendanceRepository(session)
    can_mark = lambda class_session_id, lecturer_id: lecturer_teaches_session(
        session, class_session_id, lecturer_id
    )
    return AttendanceOperations(
        create=CreateAttendanceUseCase(
            repository, lambda values: validate_attendance(session, values), can_mark
        ),
        get=GetAttendanceUseCase(repository, can_mark),
        list_page=ListAttendanceRecordsUseCase(repository),
        update=UpdateAttendanceUseCase(
            repository, can_mark, lambda values: validate_attendance(session, values)
        ),
    )


def build_grade_component_use_cases(session: Session) -> GradeComponentOperations:
    repository = SqlModelGradeComponentRepository(session)
    grading = SqlModelGradingDependencies(session)
    classes = SqlModelCourseClassDependencies(session)

    def component_has_dependencies(component_id: str) -> bool:
        if grading.has_component(component_id):
            return True
        component = repository.get_by_id(component_id)
        return component is not None and classes.is_finalized(component.course_class_id)

    return GradeComponentOperations(
        create=CreateGradeComponentUseCase(
            repository, lambda values: validate_grade_component(session, values)
        ),
        get=GetGradeComponentUseCase(repository),
        list_page=ListGradeComponentsUseCase(repository),
        update=UpdateGradeComponentUseCase(
            repository, lambda values: validate_grade_component(session, values)
        ),
        delete=DeleteGradeComponentUseCase(repository, component_has_dependencies),
    )


def build_grade_use_cases(session: Session) -> GradeOperations:
    repository = SqlModelGradeRepository(session)
    return GradeOperations(
        create=CreateGradeUseCase(
            repository, lambda values: validate_grade(session, values)
        ),
        get=GetGradeUseCase(
            repository,
            lambda enrollment_id, lecturer_id: lecturer_can_read_grade(
                session, enrollment_id, lecturer_id
            ),
        ),
        list_page=ListGradesUseCase(repository),
        update=UpdateGradeUseCase(
            repository, lambda values: validate_grade(session, values)
        ),
        delete=DeleteGradeUseCase(
            repository, lambda values: validate_grade(session, values)
        ),
        finalize=FinalizeGradesUseCase(SqlModelGradeFinalizationGateway(session)),
    )


def build_student_profile_use_cases(session: Session) -> StudentProfileOperations:
    repository = SqlModelStudentProfileRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return StudentProfileOperations(
        create=CreateStudentProfileUseCase(
            repository, lambda values: validate_student(session, values)
        ),
        get=GetStudentProfileUseCase(repository),
        list_page=ListStudentProfilesUseCase(repository),
        update=UpdateStudentProfileUseCase(
            repository, lambda values: validate_student(session, values)
        ),
        delete=DeleteStudentProfileUseCase(repository, enrollments.has_student),
    )


def build_lecturer_profile_use_cases(session: Session) -> LecturerProfileOperations:
    repository = SqlModelLecturerProfileRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    grading = SqlModelGradingDependencies(session)
    attendance = SqlModelAttendanceDependencies(session)
    return LecturerProfileOperations(
        create=CreateLecturerProfileUseCase(
            repository, lambda values: validate_lecturer(session, values)
        ),
        get=GetLecturerProfileUseCase(repository),
        list_page=ListLecturerProfilesUseCase(repository),
        update=UpdateLecturerProfileUseCase(
            repository, lambda values: validate_lecturer(session, values)
        ),
        delete=DeleteLecturerProfileUseCase(
            repository,
            lambda id: (
                classes.has_lecturer_assignment(id)
                or schedule.has_lecturer_session(id)
                or classes.has_lecturer_finalization(id)
                or grading.has_lecturer_grades(id)
                or attendance.has_lecturer_marks(id)
            ),
        ),
    )


def create_app(config: AppConfig | None = None) -> FastAPI:
    settings = config if config is not None else app_config

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[LifespanState]:
        engine = create_database_engine(str(settings.database_url))
        redis_client = create_redis_client(str(settings.redis_url))
        try:
            passwords = await run_in_threadpool(Argon2PasswordService)
            sessions = RedisSessionStore(redis_client)

            def build_auth_use_cases(session: Session) -> AuthUseCases:
                users = SqlModelUserRepository(session)
                return AuthUseCases(
                    login=LoginUseCase(
                        users, sessions, passwords, settings.auth_session_ttl_seconds
                    ),
                    authenticate=AuthenticateUseCase(users, sessions),
                    change_password=ChangePasswordUseCase(users, sessions, passwords),
                    create_user=CreateUserUseCase(users, passwords),
                    get_user=GetUserUseCase(users),
                    list_users=ListUsersUseCase(users),
                    logout=LogoutUseCase(sessions),
                    reset_user_password=ResetUserPasswordUseCase(
                        users, sessions, passwords
                    ),
                    update_user=UpdateUserUseCase(
                        users,
                        lambda user_id, role: can_change_user_role(
                            session, user_id, role
                        ),
                    ),
                )

            yield {
                "resources": AppResources(
                    config=settings,
                    database_engine=engine,
                    room_use_cases=build_room_use_cases,
                    course_class_use_cases=build_course_class_use_cases,
                    teaching_assignment_use_cases=build_teaching_assignment_use_cases,
                    lesson_period_use_cases=build_lesson_period_use_cases,
                    class_schedule_use_cases=build_class_schedule_use_cases,
                    class_session_use_cases=build_class_session_use_cases,
                    exam_schedule_use_cases=build_exam_schedule_use_cases,
                    registration_period_use_cases=build_registration_period_use_cases,
                    enrollment_use_cases=build_enrollment_use_cases,
                    attendance_use_cases=build_attendance_use_cases,
                    grade_component_use_cases=build_grade_component_use_cases,
                    grade_use_cases=build_grade_use_cases,
                    student_profile_use_cases=build_student_profile_use_cases,
                    lecturer_profile_use_cases=build_lecturer_profile_use_cases,
                    auth_use_cases=build_auth_use_cases,
                    curriculum_use_cases=build_curriculum_use_cases,
                    calendar_use_cases=build_calendar_use_cases,
                    course_use_cases=build_course_use_cases,
                )
            }
        finally:
            try:
                await run_in_threadpool(redis_client.close)
            finally:
                engine.dispose()

    application = FastAPI(lifespan=lifespan)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(auth_router)
    application.include_router(curriculum_router)
    application.include_router(academic_year_router)
    application.include_router(semester_router)
    application.include_router(course_router)
    application.include_router(student_router)
    application.include_router(lecturer_router)
    application.include_router(room_router)
    application.include_router(course_class_router)
    application.include_router(teaching_assignment_router)
    application.include_router(lesson_period_router)
    application.include_router(class_schedule_router)
    application.include_router(class_session_router)
    application.include_router(exam_schedule_router)
    application.include_router(registration_period_router)
    application.include_router(enrollment_router)
    application.include_router(student_enrollment_router)
    application.include_router(attendance_router)
    application.include_router(grade_component_router)
    application.include_router(grade_router)
    return application


app = create_app()
