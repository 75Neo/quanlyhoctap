"""Composition of enrollment use cases."""

from sqlmodel import Session

from app.modules.academic.application.use_cases.calendar_get_semester import (
    GetSemesterUseCase,
)
from app.modules.course_class.infrastructure.adapters.attendance_dependency_queries import (
    SqlModelAttendanceDependencies,
)
from app.modules.enrollment.application.contracts.operations import (
    EnrollmentOperations,
    RegistrationPeriodOperations,
)
from app.modules.enrollment.application.use_cases import (
    CancelCourseRegistrationUseCase,
    CloseRegistrationPeriodUseCase,
    CreateEnrollmentUseCase,
    CreateRegistrationPeriodUseCase,
    DeleteEnrollmentUseCase,
    DeleteRegistrationPeriodUseCase,
    GetEnrollmentUseCase,
    GetRegistrationPeriodUseCase,
    ListEnrollmentsUseCase,
    ListRegistrationPeriodsUseCase,
    OpenRegistrationPeriodUseCase,
    RegisterCourseClassUseCase,
    UpdateEnrollmentUseCase,
    UpdateRegistrationPeriodUseCase,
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
from app.modules.grading.infrastructure.adapters.dependency_queries import (
    SqlModelGradingDependencies,
)


def build_registration_period_use_cases(
    session: Session, semester_get: GetSemesterUseCase
) -> RegistrationPeriodOperations:
    repository = SqlModelRegistrationPeriodRepository(session)
    enrollments = SqlModelEnrollmentDependencies(session)
    return RegistrationPeriodOperations(
        create=CreateRegistrationPeriodUseCase(
            repository,
            lambda values: validate_registration_period(session, values, semester_get),
        ),
        get=GetRegistrationPeriodUseCase(repository),
        list_page=ListRegistrationPeriodsUseCase(repository),
        update=UpdateRegistrationPeriodUseCase(
            repository,
            lambda values: validate_registration_period(session, values, semester_get),
        ),
        delete=DeleteRegistrationPeriodUseCase(
            repository, enrollments.has_registration_period
        ),
        open=OpenRegistrationPeriodUseCase(
            repository,
            lambda values: validate_registration_period(session, values, semester_get),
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
