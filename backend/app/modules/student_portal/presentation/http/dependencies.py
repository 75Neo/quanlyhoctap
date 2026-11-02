"""FastAPI dependency that hands routers the student portal queries."""

from typing import Annotated

from fastapi import Depends

from app.container import ContainerDependency, SessionDependency
from app.modules.student_portal.application.queries import StudentPortalQueries


def get_student_portal_queries(
    container: ContainerDependency, session: SessionDependency
) -> StudentPortalQueries:
    return container.student_portal_queries(session)


StudentPortalQueriesDependency = Annotated[
    StudentPortalQueries, Depends(get_student_portal_queries)
]

__all__ = ["StudentPortalQueriesDependency", "get_student_portal_queries"]
