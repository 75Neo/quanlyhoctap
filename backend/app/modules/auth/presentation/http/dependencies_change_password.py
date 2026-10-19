from typing import Annotated

from fastapi import Depends

from app.modules.auth.application.use_cases import ChangePasswordUseCase
from app.modules.auth.presentation.http.dependencies_use_cases import (
    AuthUseCasesDependency,
)


def get_change_password_use_case(
    use_cases: AuthUseCasesDependency,
) -> ChangePasswordUseCase:
    return use_cases.change_password


ChangePasswordDependency = Annotated[
    ChangePasswordUseCase, Depends(get_change_password_use_case)
]
