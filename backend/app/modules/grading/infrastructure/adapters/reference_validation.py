from collections.abc import Mapping
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlmodel import Session, col, func, select

from app.modules.auth.infrastructure.persistence.repositories.sqlmodel_lecturer_profile_repository import (
    SqlModelLecturerProfileRepository,
)
from app.modules.course_class.domain.types import CourseClassStatus, GradingStatus
from app.modules.course_class.infrastructure.persistence.models.sqlmodel_course_class import (
    SqlModelCourseClass,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_course_class_repository import (
    SqlModelCourseClassRepository,
)
from app.modules.course_class.infrastructure.persistence.repositories.sqlmodel_teaching_assignment_repository import (
    SqlModelTeachingAssignmentRepository,
)
from app.modules.enrollment.infrastructure.persistence.repositories.sqlmodel_enrollment_repository import (
    SqlModelEnrollmentRepository,
)
from app.modules.grading.domain.types.grading_scale import (
    MAX_SCORE,
    is_required_component,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)
from app.modules.grading.infrastructure.persistence.repositories.sqlmodel_grade_component_repository import (
    SqlModelGradeComponentRepository,
)


def lecturer_can_read_grade(
    session: Session, enrollment_id: str, lecturer_id: str
) -> bool:
    enrollment = SqlModelEnrollmentRepository(session).get_by_id(enrollment_id)
    return enrollment is not None and (
        SqlModelTeachingAssignmentRepository(
            session
        ).get_by_course_class_id_and_lecturer_id(
            enrollment.course_class_id, lecturer_id
        )
        is not None
    )


def validate_grade_component(session: Session, values: Mapping[str, Any]) -> str | None:
    class_id = str(values["course_class_id"])
    session.get(SqlModelCourseClass, UUID(class_id), with_for_update=True)
    course_class = SqlModelCourseClassRepository(session).get_by_id(class_id)
    if (
        course_class is None
        or course_class.grading_status == GradingStatus.FINALIZED
        or course_class.status == CourseClassStatus.CANCELLED
    ):
        return "grade component requires a non-finalized course class"
    if values["max_score"] != MAX_SCORE:
        return "Grade components must use the 10-point scale"
    if values["weight"] <= 0 or values["weight"] > 100:
        return "weight must be between 0 and 100 (exclusive of zero)"
    component_id = str(values.get("id"))
    components = session.exec(
        select(SqlModelGradeComponent).where(
            col(SqlModelGradeComponent.course_class_id) == UUID(class_id)
        )
    ).all()
    others = [row for row in components if str(row.id) != component_id]
    if any(row.name == values["name"] for row in others):
        return "grade component name already used for this class"
    if sum((row.weight for row in others), Decimal(0)) + values["weight"] > 100:
        return "total grade component weight exceeds 100"
    if any(row.display_order == values["display_order"] for row in others):
        return "display_order already used for this class"
    if values.get("id") is not None:
        stored = SqlModelGradeComponentRepository(session).get_by_id(component_id)
        if stored is not None:
            if stored.course_class_id != class_id:
                return "grade component cannot be moved to another class"
            if stored.name != values["name"] and (
                is_required_component(stored.name)
                or is_required_component(values["name"])
            ):
                return "attendance and exam components cannot be renamed"
            graded = session.exec(
                select(func.count())
                .select_from(SqlModelGrade)
                .where(col(SqlModelGrade.grade_component_id) == UUID(component_id))
            ).one()
            if graded and (
                stored.weight != values["weight"]
                or stored.max_score != values["max_score"]
                or stored.name != values["name"]
            ):
                return "graded components cannot change their name, weight or scale"
    return None


def validate_grade(session: Session, values: Mapping[str, Any]) -> str | None:
    enrollment = None
    component = None
    value = values.get("enrollment_id")
    if value is not None:
        enrollment = SqlModelEnrollmentRepository(session).get_by_id(str(value))
        if enrollment is None:
            return "enrollment_id references a missing or incompatible enrollment"
    value = values.get("grade_component_id")
    if value is not None:
        component = SqlModelGradeComponentRepository(session).get_by_id(str(value))
        if component is None:
            return "grade_component_id references a missing or incompatible grade_component"
    lecturer_id = values.get("updated_by")
    if (
        lecturer_id is not None
        and SqlModelLecturerProfileRepository(session).get_by_user_id(str(lecturer_id))
        is None
    ):
        return "updated_by references a missing or incompatible lecturer"
    if enrollment is None or component is None or lecturer_id is None:
        return "grade requires enrollment, component and authenticated lecturer"
    if enrollment.course_class_id != component.course_class_id:
        return "grade component and enrollment belong to different classes"
    if enrollment.status.value != "REGISTERED":
        return "only registered enrollments can be graded"
    session.get(
        SqlModelCourseClass, UUID(enrollment.course_class_id), with_for_update=True
    )
    course_class = SqlModelCourseClassRepository(session).get_by_id(
        enrollment.course_class_id
    )
    if (
        course_class is None
        or course_class.grading_status == GradingStatus.FINALIZED
        or course_class.status == CourseClassStatus.CANCELLED
    ):
        return "grades cannot be changed for a finalized or missing class"
    assigned = SqlModelTeachingAssignmentRepository(
        session
    ).get_by_course_class_id_and_lecturer_id(
        enrollment.course_class_id, str(lecturer_id)
    )
    if assigned is None:
        return "lecturer is not assigned to this course class"
    score = values.get("score")
    if score is not None and (score < 0 or score > MAX_SCORE):
        return "score must be between 0 and 10"
    return None
