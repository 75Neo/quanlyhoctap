from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.resources import AcademicCalendarUseCases, ResourcesDependency, get_session


def get_calendar_use_cases(
    resources: ResourcesDependency, session: Annotated[Session, Depends(get_session)]
) -> AcademicCalendarUseCases:
    return resources.calendar_use_cases(session)


CalendarUseCasesDependency = Annotated[
    AcademicCalendarUseCases, Depends(get_calendar_use_cases)
]
