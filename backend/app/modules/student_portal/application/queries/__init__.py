"""Queries served by the student portal read model."""

from dataclasses import dataclass

from .enrollments import (
    GetEnrollmentSummaryHandler,
    GetMyEnrollmentHandler,
    ListMyEnrollmentsHandler,
)
from .progress import GetLearningProgressHandler
from .results import GetAcademicSummaryHandler, GetMyResultHandler, ListMyResultsHandler
from .rosters import GetClassRosterHandler
from .schedules import ListCalendarEventsHandler


@dataclass(frozen=True, slots=True)
class StudentPortalQueries:
    enrollments: ListMyEnrollmentsHandler
    enrollment: GetMyEnrollmentHandler
    enrollment_summary: GetEnrollmentSummaryHandler
    results: ListMyResultsHandler
    result: GetMyResultHandler
    academic_summary: GetAcademicSummaryHandler
    progress: GetLearningProgressHandler
    events: ListCalendarEventsHandler
    roster: GetClassRosterHandler


__all__ = ["StudentPortalQueries"]
