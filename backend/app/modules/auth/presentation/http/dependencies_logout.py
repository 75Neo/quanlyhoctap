from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import LogoutUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_logout_use_case(use_cases: AuthUseCasesDependency) -> LogoutUseCase:
    return use_cases.logout


LogoutDependency = Annotated[LogoutUseCase, Depends(get_logout_use_case)]
