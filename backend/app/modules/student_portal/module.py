"""Composition of the student portal queries."""

from sqlmodel import Session

from app.modules.student_portal.application.ports import StudentPortalReader
from app.modules.student_portal.application.queries import StudentPortalQueries
from app.modules.student_portal.application.queries.enrollments import (
    GetEnrollmentSummaryHandler,
    GetMyEnrollmentHandler,
    ListMyEnrollmentsHandler,
)
from app.modules.student_portal.application.queries.progress import (
    GetLearningProgressHandler,
)
from app.modules.student_portal.application.queries.results import (
    GetAcademicSummaryHandler,
    GetMyResultHandler,
    ListMyResultsHandler,
)
from app.modules.student_portal.application.queries.rosters import (
    GetClassRosterHandler,
)
from app.modules.student_portal.application.queries.schedules import (
    ListCalendarEventsHandler,
)
from app.modules.student_portal.infrastructure.read_models import (
    SqlModelStudentPortalReader,
)


def student_portal_queries(reader: StudentPortalReader) -> StudentPortalQueries:
    return StudentPortalQueries(
        enrollments=ListMyEnrollmentsHandler(reader),
        enrollment=GetMyEnrollmentHandler(reader),
        enrollment_summary=GetEnrollmentSummaryHandler(reader),
        results=ListMyResultsHandler(reader),
        result=GetMyResultHandler(reader),
        academic_summary=GetAcademicSummaryHandler(reader),
        progress=GetLearningProgressHandler(reader),
        events=ListCalendarEventsHandler(reader),
        roster=GetClassRosterHandler(reader),
    )


def build_student_portal_queries(session: Session) -> StudentPortalQueries:
    return student_portal_queries(SqlModelStudentPortalReader(session))
