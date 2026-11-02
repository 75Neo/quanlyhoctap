"""FastAPI dependencies that hand routers the module's command and query bundles."""

from typing import Annotated

from fastapi import Depends

from app.container import ContainerDependency, SessionDependency
from app.modules.enrollment.application.commands import (
    EnrollmentCommands,
    RegistrationPeriodCommands,
)
from app.modules.enrollment.application.queries import (
    EnrollmentQueries,
    RegistrationPeriodQueries,
)


def get_registration_period_commands(
    container: ContainerDependency, session: SessionDependency
) -> RegistrationPeriodCommands:
    return container.registration_period_commands(session)


RegistrationPeriodCommandsDependency = Annotated[
    RegistrationPeriodCommands, Depends(get_registration_period_commands)
]


def get_registration_period_queries(
    container: ContainerDependency, session: SessionDependency
) -> RegistrationPeriodQueries:
    return container.registration_period_queries(session)


RegistrationPeriodQueriesDependency = Annotated[
    RegistrationPeriodQueries, Depends(get_registration_period_queries)
]


def get_enrollment_commands(
    container: ContainerDependency, session: SessionDependency
) -> EnrollmentCommands:
    return container.enrollment_commands(session)


EnrollmentCommandsDependency = Annotated[
    EnrollmentCommands, Depends(get_enrollment_commands)
]


def get_enrollment_queries(
    container: ContainerDependency, session: SessionDependency
) -> EnrollmentQueries:
    return container.enrollment_queries(session)


EnrollmentQueriesDependency = Annotated[
    EnrollmentQueries, Depends(get_enrollment_queries)
]


__all__ = [
    "EnrollmentCommandsDependency",
    "EnrollmentQueriesDependency",
    "RegistrationPeriodCommandsDependency",
    "RegistrationPeriodQueriesDependency",
    "get_enrollment_commands",
    "get_enrollment_queries",
    "get_registration_period_commands",
    "get_registration_period_queries",
]
