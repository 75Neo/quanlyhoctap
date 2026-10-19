"""Application operations for this module."""

from dataclasses import dataclass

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
