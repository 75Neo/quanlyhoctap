from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlmodel import Session, col, func, select

from app.modules.academic.api import (
    CourseStatus,
    SqlModelCourse,
    SqlModelCoursePrerequisite,
)
from app.modules.auth.api import (
    SqlModelStudent,
    SqlModelStudentProfileRepository,
    StudentStatus,
)
from app.modules.course_class.api import (
    CourseClassStatus,
    GradingStatus,
    SqlModelAttendance,
    SqlModelClassSchedule,
    SqlModelCourseClass,
    SqlModelCourseClassRepository,
)
from app.modules.enrollment.domain.types import (
    CourseResult,
    EnrollmentStatus,
    RegistrationPeriodStatus,
)
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_registration_period import (
    SqlModelRegistrationPeriod,
)
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_registration_period_repository import (
    SqlModelRegistrationPeriodRepository,
)
from app.modules.grading.api import SqlModelGrade


def validate_enrollment(session: Session, values: Mapping[str, Any]) -> str | None:
    student_id = str(values["student_id"])
    course_class_id = str(values["course_class_id"])
    # Serialize registrations across all classes for the same student, so the
    # per-semester credit limit cannot be exceeded by concurrent requests.
    session.get(SqlModelStudent, UUID(student_id), with_for_update=True)
    student = SqlModelStudentProfileRepository(session).get_by_user_id(student_id)
    session.get(SqlModelCourseClass, UUID(course_class_id), with_for_update=True)
    course_class = SqlModelCourseClassRepository(session).get_by_id(course_class_id)
    session.get(
        SqlModelRegistrationPeriod,
        UUID(str(values["registration_period_id"])),
        with_for_update=True,
    )
    period = SqlModelRegistrationPeriodRepository(session).get_by_id(
        str(values["registration_period_id"])
    )
    if student is None or student.student_status != StudentStatus.ACTIVE:
        return "student must exist and be active"
    if (
        course_class is None
        or course_class.status != CourseClassStatus.OPEN
        or course_class.grading_status == GradingStatus.FINALIZED
    ):
        return "course class must exist and be open"
    if period is None or period.status != RegistrationPeriodStatus.OPEN:
        return "registration period must exist and be open"
    if not period.start_at <= datetime.now(UTC) <= period.end_at:
        return "registration period is outside its registration window"
    if course_class.semester_id != period.semester_id:
        return "course class and registration period belong to different semesters"

    existing = session.exec(
        select(SqlModelEnrollment).where(
            col(SqlModelEnrollment.student_id) == UUID(student_id),
            col(SqlModelEnrollment.course_class_id) == UUID(course_class_id),
        )
    ).first()
    if existing is not None and str(existing.id) != str(values.get("id")):
        return "student already registered for this course class"
    active = session.exec(
        select(func.count())
        .select_from(SqlModelEnrollment)
        .where(
            col(SqlModelEnrollment.course_class_id) == UUID(course_class_id),
            col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
        )
    ).one()
    if active >= course_class.capacity and (
        existing is None or existing.status != EnrollmentStatus.REGISTERED
    ):
        return "course class is full"

    credits = session.exec(
        select(func.coalesce(func.sum(SqlModelCourse.credits), 0))
        .select_from(SqlModelEnrollment)
        .join(
            SqlModelCourseClass,
            col(SqlModelEnrollment.course_class_id) == col(SqlModelCourseClass.id),
        )
        .join(
            SqlModelCourse, col(SqlModelCourseClass.course_id) == col(SqlModelCourse.id)
        )
        .where(
            col(SqlModelEnrollment.student_id) == UUID(student_id),
            col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
            col(SqlModelCourseClass.semester_id) == UUID(period.semester_id),
            col(SqlModelEnrollment.id) != UUID(str(values["id"])),
        )
    ).one()
    course = session.get(SqlModelCourse, UUID(course_class.course_id))
    if course is None or course.status != CourseStatus.ACTIVE:
        return "course class must reference an active course"
    if credits + course.credits > period.max_credits:
        return "student exceeds registration credit limit"
    overlapping_course = session.exec(
        select(SqlModelEnrollment.id)
        .join(
            SqlModelCourseClass,
            col(SqlModelEnrollment.course_class_id) == col(SqlModelCourseClass.id),
        )
        .where(
            col(SqlModelEnrollment.student_id) == UUID(student_id),
            col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
            col(SqlModelEnrollment.id) != UUID(str(values["id"])),
            col(SqlModelCourseClass.semester_id) == UUID(period.semester_id),
            col(SqlModelCourseClass.course_id) == UUID(course_class.course_id),
        )
    ).first()
    if overlapping_course is not None:
        return "student is already enrolled in this course for the semester"
    if _has_schedule_clash(session, student_id, course_class_id, values.get("id")):
        return "course class schedule clashes with another registered class"

    # Completed, passing enrollments in earlier or current semesters satisfy
    # course prerequisites. A student may retake a prerequisite to improve it.
    rank = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}
    prerequisites = session.exec(
        select(SqlModelCoursePrerequisite).where(
            col(SqlModelCoursePrerequisite.course_id) == course.id
        )
    ).all()
    for prerequisite in prerequisites:
        grades = session.exec(
            select(SqlModelEnrollment.letter_grade)
            .join(
                SqlModelCourseClass,
                col(SqlModelEnrollment.course_class_id) == col(SqlModelCourseClass.id),
            )
            .where(
                col(SqlModelEnrollment.student_id) == UUID(student_id),
                col(SqlModelEnrollment.status) == EnrollmentStatus.COMPLETED,
                col(SqlModelEnrollment.result) == CourseResult.PASS,
                col(SqlModelCourseClass.course_id)
                == prerequisite.prerequisite_course_id,
            )
        ).all()
        required = rank.get(prerequisite.minimum_grade)
        if required is None or not any(
            grade is not None and rank.get(grade, -1) >= required for grade in grades
        ):
            return "student has not met the minimum grade for a course prerequisite"
    return None


def _has_schedule_clash(
    session: Session, student_id: str, course_class_id: str, enrollment_id: Any
) -> bool:
    """Whether a weekly slot of the class overlaps one of the student's classes."""
    target = session.exec(
        select(SqlModelClassSchedule).where(
            col(SqlModelClassSchedule.course_class_id) == UUID(course_class_id)
        )
    ).all()
    if not target:
        return False
    query = (
        select(SqlModelClassSchedule)
        .join(
            SqlModelEnrollment,
            col(SqlModelEnrollment.course_class_id)
            == col(SqlModelClassSchedule.course_class_id),
        )
        .where(
            col(SqlModelEnrollment.student_id) == UUID(student_id),
            col(SqlModelEnrollment.status) == EnrollmentStatus.REGISTERED,
            col(SqlModelEnrollment.course_class_id) != UUID(course_class_id),
        )
    )
    if enrollment_id is not None:
        query = query.where(col(SqlModelEnrollment.id) != UUID(str(enrollment_id)))
    registered = session.exec(query).all()
    return any(
        slot.day_of_week == other.day_of_week
        and slot.start_period_no <= other.end_period_no
        and other.start_period_no <= slot.end_period_no
        and slot.start_date <= other.end_date
        and other.start_date <= slot.end_date
        for slot in target
        for other in registered
    )


def can_cancel_enrollment(
    session: Session, enrollment_id: str, student_id: str
) -> str | None:
    enrollment = session.get(SqlModelEnrollment, UUID(enrollment_id))
    if enrollment is None:
        return "enrollment does not belong to this student"
    session.get(SqlModelCourseClass, enrollment.course_class_id, with_for_update=True)
    session.refresh(enrollment, with_for_update=True)
    if enrollment is None or str(enrollment.student_id) != student_id:
        return "enrollment does not belong to this student"
    if enrollment.status != EnrollmentStatus.REGISTERED:
        return "enrollment is not active"
    for model in (SqlModelGrade, SqlModelAttendance):
        if (
            session.exec(
                select(model.enrollment_id).where(
                    col(model.enrollment_id) == enrollment.id
                )
            ).first()
            is not None
        ):
            return "cannot cancel an enrollment after grading or attendance"
    period = SqlModelRegistrationPeriodRepository(session).get_by_id(
        str(enrollment.registration_period_id)
    )
    if period is None or datetime.now(UTC) > period.cancel_until:
        return "cancellation deadline has passed"
    return None
