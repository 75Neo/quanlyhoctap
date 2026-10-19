from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.modules.auth.presentation.http.dependencies_database import get_session
from app.resources import AuthUseCases, ResourcesDependency


def get_auth_use_cases(
    resources: ResourcesDependency, session: Annotated[Session, Depends(get_session)]
) -> AuthUseCases:
    return resources.auth_use_cases(session)


AuthUseCasesDependency = Annotated[AuthUseCases, Depends(get_auth_use_cases)]
