from typing import Annotated

from fastapi import Depends

from app.modules.academic.application.use_cases import CreateCurriculumUseCase
from app.modules.academic.presentation.http.curriculums_dependencies_use_cases import (
    CurriculumUseCasesDependency,
)


def get_create_curriculum_use_case(
    use_cases: CurriculumUseCasesDependency,
) -> CreateCurriculumUseCase:
    return use_cases.create_curriculum


CreateCurriculumDependency = Annotated[
    CreateCurriculumUseCase, Depends(get_create_curriculum_use_case)
]
