"""FastAPI dependencies that hand routers the module's command and query bundles."""

from typing import Annotated

from fastapi import Depends

from app.container import ContainerDependency, SessionDependency
from app.modules.grading.application.commands import (
    GradeCommands,
    GradeComponentCommands,
    GradeImportCommands,
)
from app.modules.grading.application.queries import (
    GradeComponentQueries,
    GradeImportQueries,
    GradeQueries,
)


def get_grade_component_commands(
    container: ContainerDependency, session: SessionDependency
) -> GradeComponentCommands:
    return container.grade_component_commands(session)


GradeComponentCommandsDependency = Annotated[
    GradeComponentCommands, Depends(get_grade_component_commands)
]


def get_grade_component_queries(
    container: ContainerDependency, session: SessionDependency
) -> GradeComponentQueries:
    return container.grade_component_queries(session)


GradeComponentQueriesDependency = Annotated[
    GradeComponentQueries, Depends(get_grade_component_queries)
]


def get_grade_commands(
    container: ContainerDependency, session: SessionDependency
) -> GradeCommands:
    return container.grade_commands(session)


GradeCommandsDependency = Annotated[GradeCommands, Depends(get_grade_commands)]


def get_grade_queries(
    container: ContainerDependency, session: SessionDependency
) -> GradeQueries:
    return container.grade_queries(session)


GradeQueriesDependency = Annotated[GradeQueries, Depends(get_grade_queries)]


def get_grade_import_commands(
    container: ContainerDependency, session: SessionDependency
) -> GradeImportCommands:
    return container.grade_import_commands(session)


GradeImportCommandsDependency = Annotated[
    GradeImportCommands, Depends(get_grade_import_commands)
]


def get_grade_import_queries(
    container: ContainerDependency, session: SessionDependency
) -> GradeImportQueries:
    return container.grade_import_queries(session)


GradeImportQueriesDependency = Annotated[
    GradeImportQueries, Depends(get_grade_import_queries)
]

__all__ = [
    "GradeCommandsDependency",
    "GradeComponentCommandsDependency",
    "GradeComponentQueriesDependency",
    "GradeImportCommandsDependency",
    "GradeImportQueriesDependency",
    "GradeQueriesDependency",
    "get_grade_commands",
    "get_grade_component_commands",
    "get_grade_component_queries",
    "get_grade_import_commands",
    "get_grade_import_queries",
    "get_grade_queries",
]
