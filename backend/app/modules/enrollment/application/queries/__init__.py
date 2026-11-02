"""Queries handled by the enrollment module, grouped per feature."""

from dataclasses import dataclass

from .enrollments import GetEnrollmentHandler, ListEnrollmentsHandler
from .periods import GetRegistrationPeriodHandler, ListRegistrationPeriodsHandler


@dataclass(frozen=True, slots=True)
class RegistrationPeriodQueries:
    get: GetRegistrationPeriodHandler
    list_page: ListRegistrationPeriodsHandler


@dataclass(frozen=True, slots=True)
class EnrollmentQueries:
    get: GetEnrollmentHandler
    list_page: ListEnrollmentsHandler


__all__ = ["EnrollmentQueries", "RegistrationPeriodQueries"]
