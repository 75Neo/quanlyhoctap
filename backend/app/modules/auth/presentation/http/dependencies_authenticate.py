from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import AuthenticateUseCase
from app.modules.auth.domain.entities import User
from app.modules.auth.presentation.http.dependencies_session import SessionToken
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)
from app.modules.auth.presentation.http.errors import unwrap_result


def get_authenticate_use_case(use_cases: AuthUseCasesDependency) -> AuthenticateUseCase:
    return use_cases.authenticate


AuthenticateDependency = Annotated[
    AuthenticateUseCase, Depends(get_authenticate_use_case)
]


def get_current_user(use_case: AuthenticateDependency, token: SessionToken) -> User:
    return unwrap_result(use_case.execute(token))


CurrentUser = Annotated[User, Depends(get_current_user)]
