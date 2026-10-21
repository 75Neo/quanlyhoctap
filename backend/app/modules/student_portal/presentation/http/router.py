"""Current-user study records and class roster download."""

import csv
from datetime import date, datetime, timedelta
from io import StringIO
from typing import Annotated
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    CurrentUser,
    require_roles,
    verify_request_origin,
)
from app.modules.enrollment.presentation.http.enrollments_schemas_enrollment import (
    EnrollmentResponse,
)
from app.modules.student_portal.application.service import StudentPortalService
from app.modules.student_portal.infrastructure.queries import StudentPortalQueries
from app.modules.student_portal.presentation.http.schemas import (
    AcademicSummary,
    CalendarEvent,
    ClassRosterStudent,
    CurriculumCourseProgress,
    CurriculumProgress,
    EnrollmentSummary,
    LearningProgress,
    PublishedResult,
)
from app.resources import get_session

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


def get_portal(
    session: Annotated[Session, Depends(get_session)],
) -> StudentPortalService:
    return StudentPortalService(StudentPortalQueries(session))


Portal = Annotated[StudentPortalService, Depends(get_portal)]
Db = Annotated[Session, Depends(get_session)]


def _not_found(error: LookupError) -> HTTPException:
    return HTTPException(status_code=404, detail=str(error))


@student_portal_router.get("/enrollments/summary")
def enrollment_summary(user: CurrentUser, portal: Portal) -> EnrollmentSummary:
    return EnrollmentSummary.model_validate(portal.enrollment_summary(user.id))


@student_portal_router.get("/enrollments/{id}")
def enrollment_detail(
    id: UUID, user: CurrentUser, portal: Portal
) -> EnrollmentResponse:
    try:
        return EnrollmentResponse.model_validate(portal.enrollment(user.id, str(id)))
    except LookupError as error:
        raise _not_found(error) from error


@student_portal_router.get("/results")
def my_results(
    user: CurrentUser, portal: Portal, semester_id: UUID | None = None
) -> list[PublishedResult]:
    return [
        PublishedResult.model_validate(item)
        for item in portal.results(user.id, semester_id)
    ]


@student_portal_router.get("/results/{course_class_id}")
def my_result(
    course_class_id: UUID, user: CurrentUser, portal: Portal
) -> PublishedResult:
    try:
        return PublishedResult.model_validate(
            portal.result(user.id, str(course_class_id))
        )
    except LookupError as error:
        raise _not_found(error) from error


@student_portal_router.get("/academic-summary")
def my_academic_summary(
    user: CurrentUser, portal: Portal, semester_id: UUID | None = None
) -> AcademicSummary:
    return AcademicSummary.model_validate(portal.academic_summary(user.id, semester_id))


@student_portal_router.get("/learning-progress")
def my_learning_progress(user: CurrentUser, portal: Portal) -> LearningProgress:
    try:
        return LearningProgress.model_validate(portal.progress(user.id)[0])
    except LookupError as error:
        raise _not_found(error) from error


@student_portal_router.get("/learning-progress/courses")
def my_progress_courses(
    user: CurrentUser, portal: Portal
) -> list[CurriculumCourseProgress]:
    try:
        return [
            CurriculumCourseProgress.model_validate(item)
            for item in portal.progress(user.id)[1]
        ]
    except LookupError as error:
        raise _not_found(error) from error


@student_portal_router.get("/learning-progress/curriculum")
def my_progress_curriculum(user: CurrentUser, portal: Portal) -> CurriculumProgress:
    try:
        summary, courses = portal.progress(user.id)
        return CurriculumProgress.model_validate(
            {"curriculum": summary, "courses": courses}
        )
    except LookupError as error:
        raise _not_found(error) from error


def _date_window(from_date: date | None, to_date: date | None) -> tuple[date, date]:
    start = from_date or datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    end = to_date or (start + timedelta(days=6))
    if end < start or (end - start).days > 90:
        raise HTTPException(status_code=422, detail="Date range must be 0 to 90 days")
    return start, end


@student_portal_router.get("/schedules/classes")
def my_class_schedule(
    user: CurrentUser,
    db: Db,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[CalendarEvent]:
    start, end = _date_window(from_date, to_date)
    return [
        CalendarEvent.model_validate(item)
        for item in StudentPortalQueries(db).events(user.id, False, start, end, False)
    ]


@student_portal_router.get("/schedules/exams")
def my_exam_schedule(
    user: CurrentUser,
    db: Db,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[CalendarEvent]:
    start, end = _date_window(from_date, to_date)
    return [
        CalendarEvent.model_validate(item)
        for item in StudentPortalQueries(db).events(user.id, False, start, end, True)
    ]


@lecturer_schedule_router.get("/teaching")
def my_teaching_schedule(
    user: CurrentUser,
    db: Db,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[CalendarEvent]:
    start, end = _date_window(from_date, to_date)
    return [
        CalendarEvent.model_validate(item)
        for item in StudentPortalQueries(db).events(user.id, True, start, end, False)
    ]


def _class_roster(course_class_id: UUID, user: CurrentUser, db: Db) -> list[dict]:
    try:
        return StudentPortalQueries(db).roster(
            course_class_id, user.id, user.role in (Role.ADMIN, Role.ACADEMIC_AFFAIRS)
        )
    except LookupError as error:
        raise _not_found(error) from error
    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error


@roster_export_router.get("/{course_class_id}/students", response_model=list[ClassRosterStudent])
def get_class_roster(
    course_class_id: UUID, user: CurrentUser, db: Db, response: Response
) -> list[ClassRosterStudent]:
    response.headers["Cache-Control"] = "no-store"
    return [
        ClassRosterStudent.model_validate(row)
        for row in _class_roster(course_class_id, user, db)
    ]


@roster_export_router.get("/{course_class_id}/students/export", response_class=Response)
def export_class_roster(course_class_id: UUID, user: CurrentUser, db: Db) -> Response:
    rows = _class_roster(course_class_id, user, db)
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
