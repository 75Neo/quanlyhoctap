from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CalendarNotFound:
    resource: str


@dataclass(frozen=True, slots=True)
class CalendarConflict:
    message: str


type CalendarError = CalendarNotFound | CalendarConflict
