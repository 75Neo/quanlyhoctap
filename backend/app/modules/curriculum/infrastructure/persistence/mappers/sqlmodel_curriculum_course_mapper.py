from uuid import UUID

from app.modules.curriculum.domain.entities import CurriculumCourse
from app.modules.curriculum.infrastructure.persistence.models import (
    SqlModelCurriculumCourse,
)


class SqlModelCurriculumCourseMapper:
    @staticmethod
    def to_model(course: CurriculumCourse) -> SqlModelCurriculumCourse:
        return SqlModelCurriculumCourse(
            curriculum_id=UUID(course.curriculum_id),
            course_id=UUID(course.course_id),
            recommended_semester=course.recommended_semester,
            is_required=course.is_required,
            course_group=course.course_group,
        )

    @staticmethod
    def to_domain(model: SqlModelCurriculumCourse) -> CurriculumCourse:
        return CurriculumCourse(
            curriculum_id=str(model.curriculum_id),
            course_id=str(model.course_id),
            recommended_semester=model.recommended_semester,
            is_required=model.is_required,
            course_group=model.course_group,
        )
