from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import LoginUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_login_use_case(use_cases: AuthUseCasesDependency) -> LoginUseCase:
    return use_cases.login


LoginDependency = Annotated[LoginUseCase, Depends(get_login_use_case)]
