"""FastAPI dependencies for the academic module: command/query bundles and access guards."""

from typing import Annotated

from fastapi import Depends

from app.container import ContainerDependency, SessionDependency
from app.modules.academic.application.commands import (
    AcademicCalendarCommands,
    CourseCommands,
    CurriculumCommands,
)
from app.modules.academic.application.commands.curriculums.create_curriculum import (
    CreateCurriculumHandler,
)
from app.modules.academic.application.queries import (
    AcademicCalendarQueries,
    CourseQueries,
    CurriculumQueries,
)


def get_curriculum_commands(
    container: ContainerDependency, session: SessionDependency
) -> CurriculumCommands:
    return container.curriculum_commands(session)


CurriculumCommandsDependency = Annotated[
    CurriculumCommands, Depends(get_curriculum_commands)
]


def get_curriculum_queries(
    container: ContainerDependency, session: SessionDependency
) -> CurriculumQueries:
    return container.curriculum_queries(session)


CurriculumQueriesDependency = Annotated[
    CurriculumQueries, Depends(get_curriculum_queries)
]


def get_course_commands(
    container: ContainerDependency, session: SessionDependency
) -> CourseCommands:
    return container.course_commands(session)


CourseCommandsDependency = Annotated[CourseCommands, Depends(get_course_commands)]


def get_course_queries(
    container: ContainerDependency, session: SessionDependency
) -> CourseQueries:
    return container.course_queries(session)


CourseQueriesDependency = Annotated[CourseQueries, Depends(get_course_queries)]


def get_academic_calendar_commands(
    container: ContainerDependency, session: SessionDependency
) -> AcademicCalendarCommands:
    return container.academic_calendar_commands(session)


AcademicCalendarCommandsDependency = Annotated[
    AcademicCalendarCommands, Depends(get_academic_calendar_commands)
]


def get_academic_calendar_queries(
    container: ContainerDependency, session: SessionDependency
) -> AcademicCalendarQueries:
    return container.academic_calendar_queries(session)


AcademicCalendarQueriesDependency = Annotated[
    AcademicCalendarQueries, Depends(get_academic_calendar_queries)
]


def get_create_curriculum_handler(
    commands: CurriculumCommandsDependency,
) -> CreateCurriculumHandler:
    return commands.create_curriculum


CreateCurriculumDependency = Annotated[
    CreateCurriculumHandler, Depends(get_create_curriculum_handler)
]
