"""Read-only projections across existing modules; no new persistence tables."""

from datetime import date, timedelta
from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.academic.infrastructure.persistence.models.sqlmodel_course import (
    SqlModelCourse,
)
from app.modules.academic.infrastructure.persistence.models.sqlmodel_curriculum import (
    SqlModelCurriculum,
)
from app.modules.academic.infrastructure.persistence.models.sqlmodel_curriculum_course import (
    SqlModelCurriculumCourse,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_student import (
    SqlModelStudent,
)
from app.modules.auth.infrastructure.persistence.models.sqlmodel_user import (
    SqlModelUser,
)
from app.modules.course_class.domain.types import GradingStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_schedule import (
    SqlModelClassSchedule,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_class_session import (
    SqlModelClassSession,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_exam_schedule import (
    SqlModelExamSchedule,
)
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_teaching_assignment import (
    SqlModelTeachingAssignment,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)


class StudentPortalQueries:
    def __init__(self, session: Session):
        self.session = session

    def enrollments(
        self, student_id: str, semester_id: UUID | None = None
    ) -> list[dict]:
        statement = (
            select(SqlModelEnrollment, SqlModelCourseClass, SqlModelCourse)
            .join(
                SqlModelCourseClass,
                col(SqlModelEnrollment.course_class_id) == col(SqlModelCourseClass.id),
            )
            .join(
                SqlModelCourse,
                col(SqlModelCourseClass.course_id) == col(SqlModelCourse.id),
            )
            .where(SqlModelEnrollment.student_id == UUID(student_id))
        )
        if semester_id:
            statement = statement.where(SqlModelCourseClass.semester_id == semester_id)
        rows = self.session.exec(
            statement.order_by(col(SqlModelEnrollment.registered_at).desc())
        ).all()
        class_ids = {course_class.id for _, course_class, _ in rows}
        lecturers: dict[UUID, list[dict]] = {class_id: [] for class_id in class_ids}
        if class_ids:
            assignments = self.session.exec(
                select(SqlModelTeachingAssignment, SqlModelUser)
                .join(
                    SqlModelUser,
                    col(SqlModelTeachingAssignment.lecturer_id) == col(SqlModelUser.id),
                )
                .where(col(SqlModelTeachingAssignment.course_class_id).in_(class_ids))
            ).all()
            for assignment, lecturer in assignments:
                lecturers[assignment.course_class_id].append(
                    {"id": str(lecturer.id), "full_name": lecturer.full_name}
                )
        return [
            {
                "id": str(e.id),
                "student_id": str(e.student_id),
                "registration_period_id": str(e.registration_period_id),
                "cancelled_at": e.cancelled_at,
                "course_class_id": str(c.id),
                "class_code": c.class_code,
                "lecturers": lecturers[c.id],
                "course_id": str(course.id),
                "course_code": course.code,
                "course_name": course.name,
                "credits": course.credits,
                "semester_id": str(c.semester_id),
                "status": e.status.value,
                "registered_at": e.registered_at,
                "final_score": e.final_score,
                "letter_grade": e.letter_grade,
                "result": e.result.value if e.result else None,
                "grading_status": c.grading_status.value,
                "finalized": c.grading_status == GradingStatus.FINALIZED,
                "enrollment_id": str(e.id),
            }
            for e, c, course in rows
        ]

    def grade_components(self, enrollment_id: str, course_class_id: str) -> list[dict]:
        statement = (
            select(SqlModelGradeComponent, SqlModelGrade)
            .join(
                SqlModelGrade,
                (
                    col(SqlModelGrade.grade_component_id)
                    == col(SqlModelGradeComponent.id)
                )
                & (col(SqlModelGrade.enrollment_id) == UUID(enrollment_id)),
                isouter=True,
            )
            .where(SqlModelGradeComponent.course_class_id == UUID(course_class_id))
            .order_by(col(SqlModelGradeComponent.display_order))
        )
        return [
            {
                "component_id": str(component.id),
                "name": component.name,
                "weight": component.weight,
                "max_score": component.max_score,
                "score": grade.score if grade else None,
            }
            for component, grade in self.session.exec(statement).all()
        ]

    def curriculum(self, student_id: str) -> tuple[dict, list[dict]]:
        student = self.session.get(SqlModelStudent, UUID(student_id))
        if student is None:
            raise LookupError("Student profile not found")
        curriculum = self.session.get(SqlModelCurriculum, student.curriculum_id)
        if curriculum is None:
            raise LookupError("Student curriculum not found")
        statement = (
            select(SqlModelCurriculumCourse, SqlModelCourse)
            .join(
                SqlModelCourse,
                col(SqlModelCurriculumCourse.course_id) == col(SqlModelCourse.id),
            )
            .where(SqlModelCurriculumCourse.curriculum_id == curriculum.id)
        )
        courses = [
            {
                "course_id": str(course.id),
                "course_code": course.code,
                "course_name": course.name,
                "credits": course.credits,
                "is_required": item.is_required,
                "course_group": item.course_group,
                "recommended_semester": item.recommended_semester,
            }
            for item, course in self.session.exec(statement).all()
        ]
        return (
            {
                "curriculum_id": str(curriculum.id),
                "name": curriculum.name,
                "total_credits": curriculum.total_credits,
            },
            courses,
        )

    def class_ids(self, actor_id: str, teaching: bool) -> list[UUID]:
        if teaching:
            query = select(SqlModelTeachingAssignment.course_class_id).where(
                SqlModelTeachingAssignment.lecturer_id == UUID(actor_id)
            )
        else:
            query = select(SqlModelEnrollment.course_class_id).where(
                SqlModelEnrollment.student_id == UUID(actor_id),
                col(SqlModelEnrollment.status) != EnrollmentStatus.CANCELLED,
            )
        return list(set(self.session.exec(query).all()))

    def events(
        self, actor_id: str, teaching: bool, start: date, end: date, exams: bool
    ) -> list[dict]:
        ids = self.class_ids(actor_id, teaching)
        if not ids:
            return []
        classes = {
            row.id: row
            for row in self.session.exec(
                select(SqlModelCourseClass).where(col(SqlModelCourseClass.id).in_(ids))
            ).all()
        }
        results: list[dict] = []
        if exams:
            schedules = self.session.exec(
                select(SqlModelExamSchedule).where(
                    col(SqlModelExamSchedule.course_class_id).in_(ids),
                    col(SqlModelExamSchedule.exam_date).between(start, end),
                )
            ).all()
            for item in schedules:
                results.append(
                    {
                        "id": str(item.id),
                        "course_class_id": str(item.course_class_id),
                        "class_code": classes[item.course_class_id].class_code,
                        "date": item.exam_date,
                        "room_id": str(item.room_id),
                        "start_period_no": item.start_period_no,
                        "end_period_no": item.end_period_no,
                        "status": item.status.value,
                        "kind": "EXAM",
                        "exam_type": item.type.value,
                    }
                )
            return sorted(results, key=lambda v: (v["date"], v["start_period_no"]))
        sessions = self.session.exec(
            select(SqlModelClassSession).where(
                col(SqlModelClassSession.course_class_id).in_(ids),
                col(SqlModelClassSession.session_date).between(start, end),
            )
        ).all()
        # Sessions override the corresponding recurring slot even when cancelled.
        overrides = {(s.class_schedule_id, s.session_date) for s in sessions}
        for s in sessions:
            if teaching and s.lecturer_id != UUID(actor_id):
                continue
            results.append(
                {
                    "id": str(s.id),
                    "course_class_id": str(s.course_class_id),
                    "class_code": classes[s.course_class_id].class_code,
                    "date": s.session_date,
                    "room_id": str(s.room_id),
                    "start_period_no": s.start_period_no,
                    "end_period_no": s.end_period_no,
                    "status": s.status.value,
                    "kind": "SESSION",
                    "topic": s.topic,
                }
            )
        recurring = self.session.exec(
            select(SqlModelClassSchedule).where(
                col(SqlModelClassSchedule.course_class_id).in_(ids),
                col(SqlModelClassSchedule.start_date) <= end,
                col(SqlModelClassSchedule.end_date) >= start,
            )
        ).all()
        for schedule in recurring:
            day = max(start, schedule.start_date)
            until = min(end, schedule.end_date)
            while day <= until:
                # Calendar convention: ISO weekdays 1 (Monday) to 7 (Sunday).
                if (
                    day.isoweekday() == schedule.day_of_week
                    and (schedule.id, day) not in overrides
                ):
                    results.append(
                        {
                            "id": str(schedule.id),
                            "course_class_id": str(schedule.course_class_id),
                            "class_code": classes[schedule.course_class_id].class_code,
                            "date": day,
                            "room_id": str(schedule.room_id),
                            "start_period_no": schedule.start_period_no,
                            "end_period_no": schedule.end_period_no,
                            "status": "SCHEDULED",
                            "kind": "RECURRING",
                        }
                    )
                day += timedelta(days=1)
        return sorted(results, key=lambda v: (v["date"], v["start_period_no"]))

    def roster(self, class_id: UUID, actor_id: str, privileged: bool) -> list[dict]:
        if self.session.get(SqlModelCourseClass, class_id) is None:
            raise LookupError("Course class not found")
        if (
            not privileged
            and self.session.get(SqlModelTeachingAssignment, (class_id, UUID(actor_id)))
            is None
        ):
            raise PermissionError("Lecturer is not assigned to this class")
        statement = (
            select(SqlModelEnrollment, SqlModelStudent, SqlModelUser)
            .join(
                SqlModelStudent,
                col(SqlModelEnrollment.student_id) == col(SqlModelStudent.user_id),
            )
            .join(SqlModelUser, col(SqlModelStudent.user_id) == col(SqlModelUser.id))
            .where(
                SqlModelEnrollment.course_class_id == class_id,
                col(SqlModelEnrollment.status) != EnrollmentStatus.CANCELLED,
            )
            .order_by(col(SqlModelStudent.student_code))
        )
        return [
            {
                "student_code": s.student_code,
                "full_name": u.full_name,
                "email": u.email,
                "status": e.status.value,
            }
            for e, s, u in self.session.exec(statement).all()
        ]
