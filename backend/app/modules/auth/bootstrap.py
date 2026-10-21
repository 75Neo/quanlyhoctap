"""Composition of auth use cases."""

from sqlmodel import Session

from app.core.config import AppConfig
from app.modules.academic.application.use_cases.curriculums_get_curriculum import (
    GetCurriculumUseCase,
)
from app.modules.auth.application.contracts.operations import (
    AuthUseCases,
    LecturerProfileOperations,
    StudentProfileOperations,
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
    StudentCurriculumUsageUseCase,
    UpdateLecturerProfileUseCase,
    UpdateStudentProfileUseCase,
    UpdateUserUseCase,
)
from app.modules.auth.application.use_cases.password_recovery import (
    PasswordRecoveryUseCases,
)
from app.modules.auth.infrastructure.adapters import (
    Argon2PasswordService,
    RedisSessionStore,
)
from app.modules.auth.infrastructure.adapters.recovery_redis_store import (
    RedisRecoveryStore,
)
from app.modules.auth.infrastructure.adapters.reference_validation import (
    can_change_user_role,
    validate_lecturer,
    validate_student,
)
from app.modules.auth.infrastructure.persistence.repositories import (
    SqlModelStudentRepository,
    SqlModelUserRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_lecturer_profile_repository import (
    SqlModelLecturerProfileRepository,
)
from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_student_profile_repository import (
    SqlModelStudentProfileRepository,
)
from app.modules.course_class.infrastructure.adapters.attendance_dependency_queries import (
    SqlModelAttendanceDependencies,
)
from app.modules.course_class.infrastructure.adapters.dependency_queries import (
    SqlModelCourseClassDependencies,
)
from app.modules.course_class.infrastructure.adapters.schedule_dependency_queries import (
    SqlModelScheduleDependencies,
)
from app.modules.enrollment.infrastructure.adapters.dependency_queries import (
    SqlModelEnrollmentDependencies,
)
from app.modules.grading.infrastructure.adapters.dependency_queries import (
    SqlModelGradingDependencies,
)


def build_auth_use_cases(
    session: Session,
    sessions: RedisSessionStore,
    passwords: Argon2PasswordService,
    settings: AppConfig,
) -> AuthUseCases:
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
        reset_user_password=ResetUserPasswordUseCase(users, sessions, passwords),
        password_recovery=PasswordRecoveryUseCases(
            users, sessions, passwords, RedisRecoveryStore(sessions.client)
        ),
        update_user=UpdateUserUseCase(
            users,
            lambda user_id, role: can_change_user_role(session, user_id, role),
        ),
    )


def build_student_curriculum_usage_use_case(
    session: Session,
) -> StudentCurriculumUsageUseCase:
    return StudentCurriculumUsageUseCase(SqlModelStudentRepository(session))


def build_student_profile_use_cases(
    session: Session, curriculum_get: GetCurriculumUseCase
) -> StudentProfileOperations:
    repository = SqlModelStudentProfileRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return StudentProfileOperations(
        create=CreateStudentProfileUseCase(
            repository, lambda values: validate_student(session, values, curriculum_get)
        ),
        get=GetStudentProfileUseCase(repository),
        list_page=ListStudentProfilesUseCase(repository),
        update=UpdateStudentProfileUseCase(
            repository, lambda values: validate_student(session, values, curriculum_get)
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
