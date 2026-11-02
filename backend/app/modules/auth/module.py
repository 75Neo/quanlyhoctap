"""Builds the module's command and query bundles from concrete adapters."""

from sqlmodel import Session

from app.core.config import AppConfig
from app.modules.academic.api import GetCurriculumHandler
from app.modules.auth.application.commands import (
    AuthCommands,
    LecturerProfileCommands,
    RecoveryCommands,
    StudentProfileCommands,
)
from app.modules.auth.application.commands.lecturers.create_lecturer_profile import (
    CreateLecturerProfileHandler,
)
from app.modules.auth.application.commands.lecturers.delete_lecturer_profile import (
    DeleteLecturerProfileHandler,
)
from app.modules.auth.application.commands.lecturers.update_lecturer_profile import (
    UpdateLecturerProfileHandler,
)
from app.modules.auth.application.commands.recovery.complete_password_recovery import (
    CompletePasswordRecoveryHandler,
)
from app.modules.auth.application.commands.recovery.issue_recovery_link import (
    IssueRecoveryLinkHandler,
)
from app.modules.auth.application.commands.recovery.mark_recovery_link_sent import (
    MarkRecoveryLinkSentHandler,
)
from app.modules.auth.application.commands.recovery.reject_recovery_request import (
    RejectRecoveryRequestHandler,
)
from app.modules.auth.application.commands.recovery.request_password_recovery import (
    RequestPasswordRecoveryHandler,
)
from app.modules.auth.application.commands.sessions.login import LoginHandler
from app.modules.auth.application.commands.sessions.logout import LogoutHandler
from app.modules.auth.application.commands.students.create_student_profile import (
    CreateStudentProfileHandler,
)
from app.modules.auth.application.commands.students.delete_student_profile import (
    DeleteStudentProfileHandler,
)
from app.modules.auth.application.commands.students.update_student_profile import (
    UpdateStudentProfileHandler,
)
from app.modules.auth.application.commands.users.change_password import (
    ChangePasswordHandler,
)
from app.modules.auth.application.commands.users.create_user import CreateUserHandler
from app.modules.auth.application.commands.users.reset_user_password import (
    ResetUserPasswordHandler,
)
from app.modules.auth.application.commands.users.update_user import UpdateUserHandler
from app.modules.auth.application.queries import (
    AuthQueries,
    LecturerProfileQueries,
    RecoveryQueries,
    StudentProfileQueries,
)
from app.modules.auth.application.queries.lecturers.get_lecturer_profile import (
    GetLecturerProfileHandler,
)
from app.modules.auth.application.queries.lecturers.list_lecturer_profiles import (
    ListLecturerProfilesHandler,
)
from app.modules.auth.application.queries.recovery.list_recovery_requests import (
    ListRecoveryRequestsHandler,
)
from app.modules.auth.application.queries.sessions.authenticate import (
    AuthenticateHandler,
)
from app.modules.auth.application.queries.students.get_student_profile import (
    GetStudentProfileHandler,
)
from app.modules.auth.application.queries.students.list_student_profiles import (
    ListStudentProfilesHandler,
)
from app.modules.auth.application.queries.students.student_curriculum_usage import (
    StudentCurriculumUsageReader,
)
from app.modules.auth.application.queries.users.get_user import GetUserHandler
from app.modules.auth.application.queries.users.list_users import ListUsersHandler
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
from app.modules.course_class.api import (
    SqlModelAttendanceDependencies,
    SqlModelCourseClassDependencies,
    SqlModelScheduleDependencies,
)
from app.modules.enrollment.api import SqlModelEnrollmentDependencies
from app.modules.grading.api import SqlModelGradingDependencies


def build_auth_commands(
    session: Session,
    sessions: RedisSessionStore,
    passwords: Argon2PasswordService,
    settings: AppConfig,
) -> AuthCommands:
    users = SqlModelUserRepository(session)
    return AuthCommands(
        login=LoginHandler(
            users, sessions, passwords, settings.auth_session_ttl_seconds
        ),
        change_password=ChangePasswordHandler(users, sessions, passwords),
        create_user=CreateUserHandler(users, passwords),
        logout=LogoutHandler(sessions),
        reset_user_password=ResetUserPasswordHandler(users, sessions, passwords),
        update_user=UpdateUserHandler(
            users,
            lambda user_id, role: can_change_user_role(session, user_id, role),
        ),
    )


def build_auth_queries(session: Session, sessions: RedisSessionStore) -> AuthQueries:
    users = SqlModelUserRepository(session)
    return AuthQueries(
        authenticate=AuthenticateHandler(users, sessions),
        get_user=GetUserHandler(users),
        list_users=ListUsersHandler(users),
    )


def build_recovery_commands(
    session: Session,
    sessions: RedisSessionStore,
    passwords: Argon2PasswordService,
) -> RecoveryCommands:
    users = SqlModelUserRepository(session)
    store = RedisRecoveryStore(sessions.client)
    return RecoveryCommands(
        request=RequestPasswordRecoveryHandler(users, store),
        issue=IssueRecoveryLinkHandler(users, store),
        reject=RejectRecoveryRequestHandler(store),
        mark_sent=MarkRecoveryLinkSentHandler(store),
        complete=CompletePasswordRecoveryHandler(users, sessions, passwords, store),
    )


def build_recovery_queries(sessions: RedisSessionStore) -> RecoveryQueries:
    return RecoveryQueries(
        list_page=ListRecoveryRequestsHandler(RedisRecoveryStore(sessions.client))
    )


def build_student_curriculum_usage(
    session: Session,
) -> StudentCurriculumUsageReader:
    return StudentCurriculumUsageReader(SqlModelStudentRepository(session))


def build_student_profile_commands(
    session: Session, curriculum_get: GetCurriculumHandler
) -> StudentProfileCommands:
    repository = SqlModelStudentProfileRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return StudentProfileCommands(
        create=CreateStudentProfileHandler(
            repository, lambda values: validate_student(session, values, curriculum_get)
        ),
        update=UpdateStudentProfileHandler(
            repository, lambda values: validate_student(session, values, curriculum_get)
        ),
        delete=DeleteStudentProfileHandler(repository, enrollments.has_student),
    )


def build_student_profile_queries(session: Session) -> StudentProfileQueries:
    repository = SqlModelStudentProfileRepository(session)
    return StudentProfileQueries(
        get=GetStudentProfileHandler(repository),
        list_page=ListStudentProfilesHandler(repository),
    )


def build_lecturer_profile_commands(session: Session) -> LecturerProfileCommands:
    repository = SqlModelLecturerProfileRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    schedule = SqlModelScheduleDependencies(session)
    grading = SqlModelGradingDependencies(session)
    attendance = SqlModelAttendanceDependencies(session)
    return LecturerProfileCommands(
        create=CreateLecturerProfileHandler(
            repository, lambda values: validate_lecturer(session, values)
        ),
        update=UpdateLecturerProfileHandler(
            repository, lambda values: validate_lecturer(session, values)
        ),
        delete=DeleteLecturerProfileHandler(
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


def build_lecturer_profile_queries(session: Session) -> LecturerProfileQueries:
    repository = SqlModelLecturerProfileRepository(session)
    return LecturerProfileQueries(
        get=GetLecturerProfileHandler(repository),
        list_page=ListLecturerProfilesHandler(repository),
    )
