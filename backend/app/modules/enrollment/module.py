"""Builds the module's command and query bundles from concrete adapters."""

from sqlmodel import Session

from app.modules.academic.api import GetSemesterHandler
from app.modules.course_class.api import SqlModelAttendanceDependencies
from app.modules.enrollment.application.commands import (
    EnrollmentCommands,
    RegistrationPeriodCommands,
)
from app.modules.enrollment.application.commands.enrollments.cancel_course_registration import (
    CancelCourseRegistrationHandler,
)
from app.modules.enrollment.application.commands.enrollments.create_enrollment import (
    CreateEnrollmentHandler,
)
from app.modules.enrollment.application.commands.enrollments.delete_enrollment import (
    DeleteEnrollmentHandler,
)
from app.modules.enrollment.application.commands.enrollments.register_course_class import (
    RegisterCourseClassHandler,
)
from app.modules.enrollment.application.commands.enrollments.update_enrollment import (
    UpdateEnrollmentHandler,
)
from app.modules.enrollment.application.commands.periods.close_registration_period import (
    CloseRegistrationPeriodHandler,
)
from app.modules.enrollment.application.commands.periods.create_registration_period import (
    CreateRegistrationPeriodHandler,
)
from app.modules.enrollment.application.commands.periods.delete_registration_period import (
    DeleteRegistrationPeriodHandler,
)
from app.modules.enrollment.application.commands.periods.open_registration_period import (
    OpenRegistrationPeriodHandler,
)
from app.modules.enrollment.application.commands.periods.update_registration_period import (
    UpdateRegistrationPeriodHandler,
)
from app.modules.enrollment.application.queries import (
    EnrollmentQueries,
    RegistrationPeriodQueries,
)
from app.modules.enrollment.application.queries.enrollments.get_enrollment import (
    GetEnrollmentHandler,
)
from app.modules.enrollment.application.queries.enrollments.list_enrollments import (
    ListEnrollmentsHandler,
)
from app.modules.enrollment.application.queries.periods.get_registration_period import (
    GetRegistrationPeriodHandler,
)
from app.modules.enrollment.application.queries.periods.list_registration_periods import (
    ListRegistrationPeriodsHandler,
)
from app.modules.enrollment.infrastructure.adapters.dependency_queries import (
    SqlModelEnrollmentDependencies,
)
from app.modules.enrollment.infrastructure.adapters.reference_validation import (
    can_cancel_enrollment,
    validate_enrollment,
)
from app.modules.enrollment.infrastructure.adapters.registration_validation import (
    validate_registration_period,
)
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_enrollment_repository import (
    SqlModelEnrollmentRepository,
)
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_registration_period_repository import (
    SqlModelRegistrationPeriodRepository,
)
from app.modules.grading.api import SqlModelGradingDependencies


def build_registration_period_commands(
    session: Session, semester_get: GetSemesterHandler
) -> RegistrationPeriodCommands:
    repository = SqlModelRegistrationPeriodRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return RegistrationPeriodCommands(
        create=CreateRegistrationPeriodHandler(
            repository,
            lambda values: validate_registration_period(session, values, semester_get),
        ),
        update=UpdateRegistrationPeriodHandler(
            repository,
            lambda values: validate_registration_period(session, values, semester_get),
        ),
        delete=DeleteRegistrationPeriodHandler(
            repository, enrollments.has_registration_period
        ),
        open=OpenRegistrationPeriodHandler(
            repository,
            lambda values: validate_registration_period(session, values, semester_get),
        ),
        close=CloseRegistrationPeriodHandler(repository),
    )


def build_registration_period_queries(session: Session) -> RegistrationPeriodQueries:
    repository = SqlModelRegistrationPeriodRepository(session)
    return RegistrationPeriodQueries(
        get=GetRegistrationPeriodHandler(repository),
        list_page=ListRegistrationPeriodsHandler(repository),
    )


def build_enrollment_commands(session: Session) -> EnrollmentCommands:
    repository = SqlModelEnrollmentRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    attendance = SqlModelAttendanceDependencies(session)
    grading = SqlModelGradingDependencies(session)
    create = CreateEnrollmentHandler(
        repository, lambda values: validate_enrollment(session, values)
    )
    return EnrollmentCommands(
        create=create,
        update=UpdateEnrollmentHandler(
            repository, lambda values: validate_enrollment(session, values)
        ),
        delete=DeleteEnrollmentHandler(
            repository,
            lambda id: (
                enrollments.is_completed(id)
                or grading.has_enrollment(id)
                or attendance.has_enrollment(id)
            ),
        ),
        register=RegisterCourseClassHandler(
            repository, create, lambda values: validate_enrollment(session, values)
        ),
        cancel=CancelCourseRegistrationHandler(
            repository,
            lambda enrollment_id, student_id: can_cancel_enrollment(
                session, enrollment_id, student_id
            ),
        ),
    )


def build_enrollment_queries(session: Session) -> EnrollmentQueries:
    repository = SqlModelEnrollmentRepository(session)
    return EnrollmentQueries(
        get=GetEnrollmentHandler(repository),
        list_page=ListEnrollmentsHandler(repository),
    )
