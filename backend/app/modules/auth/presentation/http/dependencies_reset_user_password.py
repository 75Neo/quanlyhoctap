from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import ResetUserPasswordUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_reset_user_password_use_case(
    use_cases: AuthUseCasesDependency,
) -> ResetUserPasswordUseCase:
    return use_cases.reset_user_password


ResetUserPasswordDependency = Annotated[
    ResetUserPasswordUseCase, Depends(get_reset_user_password_use_case)
]
