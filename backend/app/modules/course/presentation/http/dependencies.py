from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.resources import CourseUseCases, ResourcesDependency, get_session


def get_course_use_cases(
    resources: ResourcesDependency, session: Annotated[Session, Depends(get_session)]
) -> CourseUseCases:
    return resources.course_use_cases(session)


CourseUseCasesDependency = Annotated[CourseUseCases, Depends(get_course_use_cases)]
