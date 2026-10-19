from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.resources import CurriculumUseCases, ResourcesDependency, get_session


def get_curriculum_use_cases(
    resources: ResourcesDependency, session: Annotated[Session, Depends(get_session)]
) -> CurriculumUseCases:
    return resources.curriculum_use_cases(session)


CurriculumUseCasesDependency = Annotated[
    CurriculumUseCases, Depends(get_curriculum_use_cases)
]
