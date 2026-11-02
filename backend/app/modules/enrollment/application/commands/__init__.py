"""Commands handled by the enrollment module, grouped per feature."""

from dataclasses import dataclass

from .enrollments import (
    CancelCourseRegistrationHandler,
    CreateEnrollmentHandler,
    DeleteEnrollmentHandler,
    RegisterCourseClassHandler,
    UpdateEnrollmentHandler,
)
from .periods import (
    CloseRegistrationPeriodHandler,
    CreateRegistrationPeriodHandler,
    DeleteRegistrationPeriodHandler,
    OpenRegistrationPeriodHandler,
    UpdateRegistrationPeriodHandler,
)


@dataclass(frozen=True, slots=True)
class RegistrationPeriodCommands:
    create: CreateRegistrationPeriodHandler
    update: UpdateRegistrationPeriodHandler
    delete: DeleteRegistrationPeriodHandler
    open: OpenRegistrationPeriodHandler
    close: CloseRegistrationPeriodHandler


@dataclass(frozen=True, slots=True)
class EnrollmentCommands:
    create: CreateEnrollmentHandler
    update: UpdateEnrollmentHandler
    delete: DeleteEnrollmentHandler
    register: RegisterCourseClassHandler
    cancel: CancelCourseRegistrationHandler


__all__ = ["EnrollmentCommands", "RegistrationPeriodCommands"]
