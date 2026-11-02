"""Current-user study records and class roster download."""

import csv
from datetime import date, datetime, timedelta
from io import StringIO
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from app.modules.auth.api import Role
from app.modules.auth.http_api import CurrentUser, require_roles, verify_request_origin
from app.modules.enrollment.http_api import EnrollmentResponse
from app.modules.student_portal.application.queries.enrollments import (
    GetEnrollmentSummary,
    GetMyEnrollment,
)
from app.modules.student_portal.application.queries.progress import (
    GetLearningProgress,
)
from app.modules.student_portal.application.queries.results import (
    GetAcademicSummary,
    GetMyResult,
    ListMyResults,
)
from app.modules.student_portal.application.queries.rosters import GetClassRoster
from app.modules.student_portal.application.queries.schedules import (
    ListCalendarEvents,
)
from app.modules.student_portal.presentation.http.dependencies import (
    StudentPortalQueriesDependency,
)
from app.modules.student_portal.presentation.http.errors import unwrap_result
from app.modules.student_portal.presentation.http.portal.schemas import (
    AcademicSummary,
    CalendarEvent,
    ClassRosterStudent,
    CurriculumCourseProgress,
    CurriculumProgress,
    EnrollmentSummary,
    LearningProgress,
    PublishedResult,
)

student_portal_router = APIRouter(
    prefix="/my",
    tags=["StudentPortal"],
    dependencies=[Depends(verify_request_origin), Depends(require_roles(Role.STUDENT))],
)
lecturer_schedule_router = APIRouter(
    prefix="/my/schedules",
    tags=["LecturerSchedule"],
    dependencies=[
        Depends(verify_request_origin),
        Depends(require_roles(Role.LECTURER)),
    ],
)
roster_export_router = APIRouter(
    prefix="/course-classes",
    tags=["CourseClass"],
    dependencies=[
        Depends(verify_request_origin),
        Depends(require_roles(Role.ADMIN, Role.ACADEMIC_AFFAIRS, Role.LECTURER)),
    ],
)


Portal = StudentPortalQueriesDependency


@student_portal_router.get("/enrollments/summary")
def enrollment_summary(user: CurrentUser, portal: Portal) -> EnrollmentSummary:
    return EnrollmentSummary.model_validate(
        portal.enrollment_summary.handle(GetEnrollmentSummary(user.id))
    )


@student_portal_router.get("/enrollments/{id}")
def enrollment_detail(
    id: UUID, user: CurrentUser, portal: Portal
) -> EnrollmentResponse:
    return EnrollmentResponse.model_validate(
        unwrap_result(portal.enrollment.handle(GetMyEnrollment(user.id, str(id))))
    )


@student_portal_router.get("/results")
def my_results(
    user: CurrentUser, portal: Portal, semester_id: UUID | None = None
) -> list[PublishedResult]:
    return [
        PublishedResult.model_validate(item)
        for item in portal.results.handle(ListMyResults(user.id, semester_id))
    ]


@student_portal_router.get("/results/{course_class_id}")
def my_result(
    course_class_id: UUID, user: CurrentUser, portal: Portal
) -> PublishedResult:
    return PublishedResult.model_validate(
        unwrap_result(portal.result.handle(GetMyResult(user.id, str(course_class_id))))
    )


@student_portal_router.get("/academic-summary")
def my_academic_summary(
    user: CurrentUser, portal: Portal, semester_id: UUID | None = None
) -> AcademicSummary:
    return AcademicSummary.model_validate(
        portal.academic_summary.handle(GetAcademicSummary(user.id, semester_id))
    )


@student_portal_router.get("/learning-progress")
def my_learning_progress(user: CurrentUser, portal: Portal) -> LearningProgress:
    summary, _courses = _progress(portal, user.id)
    return LearningProgress.model_validate(summary)


@student_portal_router.get("/learning-progress/courses")
def my_progress_courses(
    user: CurrentUser, portal: Portal
) -> list[CurriculumCourseProgress]:
    _summary, courses = _progress(portal, user.id)
    return [CurriculumCourseProgress.model_validate(item) for item in courses]


@student_portal_router.get("/learning-progress/curriculum")
def my_progress_curriculum(user: CurrentUser, portal: Portal) -> CurriculumProgress:
    summary, courses = _progress(portal, user.id)
    return CurriculumProgress.model_validate(
        {"curriculum": summary, "courses": courses}
    )


def _progress(portal: Portal, student_id: str) -> tuple[dict, list[dict]]:
    return unwrap_result(portal.progress.handle(GetLearningProgress(student_id)))


def _date_window(from_date: date | None, to_date: date | None) -> tuple[date, date]:
    start = from_date or datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    end = to_date or (start + timedelta(days=6))
    if end < start or (end - start).days > 90:
        raise HTTPException(status_code=422, detail="Date range must be 0 to 90 days")
    return start, end


@student_portal_router.get("/schedules/classes")
def my_class_schedule(
    user: CurrentUser,
    portal: Portal,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[CalendarEvent]:
    return _events(portal, user.id, False, from_date, to_date, False)


@student_portal_router.get("/schedules/exams")
def my_exam_schedule(
    user: CurrentUser,
    portal: Portal,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[CalendarEvent]:
    return _events(portal, user.id, False, from_date, to_date, True)


@lecturer_schedule_router.get("/teaching")
def my_teaching_schedule(
    user: CurrentUser,
    portal: Portal,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[CalendarEvent]:
    return _events(portal, user.id, True, from_date, to_date, False)


def _events(
    portal: Portal,
    actor_id: str,
    teaching: bool,
    from_date: date | None,
    to_date: date | None,
    exams: bool,
) -> list[CalendarEvent]:
    start, end = _date_window(from_date, to_date)
    return [
        CalendarEvent.model_validate(item)
        for item in portal.events.handle(
            ListCalendarEvents(actor_id, teaching, start, end, exams)
        )
    ]


def _class_roster(
    course_class_id: UUID, user: CurrentUser, portal: Portal
) -> list[dict]:
    return unwrap_result(
        portal.roster.handle(
            GetClassRoster(
                course_class_id,
                user.id,
                user.role in (Role.ADMIN, Role.ACADEMIC_AFFAIRS),
            )
        )
    )


@roster_export_router.get(
    "/{course_class_id}/students", response_model=list[ClassRosterStudent]
)
def get_class_roster(
    course_class_id: UUID, user: CurrentUser, portal: Portal, response: Response
) -> list[ClassRosterStudent]:
    response.headers["Cache-Control"] = "no-store"
    return [
        ClassRosterStudent.model_validate(row)
        for row in _class_roster(course_class_id, user, portal)
    ]


@roster_export_router.get("/{course_class_id}/students/export", response_class=Response)
def export_class_roster(
    course_class_id: UUID, user: CurrentUser, portal: Portal
) -> Response:
    rows = _class_roster(course_class_id, user, portal)
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["STT", "MSSV", "Họ tên", "Email", "Trạng thái đăng ký"])
    for i, row in enumerate(rows, start=1):
        writer.writerow(
            [
                i,
                *(
                    "'" + value
                    if value.lstrip().startswith(("=", "+", "-", "@"))
                    else value
                    for value in (
                        row["student_code"],
                        row["full_name"],
                        row["email"],
                        row["status"],
                    )
                ),
            ]
        )
    return Response(
        content="\ufeff" + output.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="class-roster-{course_class_id}.csv"',
            "Cache-Control": "no-store",
        },
    )
