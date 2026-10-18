from uuid import UUID

from app.modules.course.domain.entities import CoursePrerequisite
from app.modules.course.infrastructure.persistence.models import (
    SqlModelCoursePrerequisite,
)


class SqlModelCoursePrerequisiteMapper:
    @staticmethod
    def to_model(value: CoursePrerequisite) -> SqlModelCoursePrerequisite:
        return SqlModelCoursePrerequisite(
            course_id=UUID(value.course_id),
            prerequisite_course_id=UUID(value.prerequisite_course_id),
            minimum_grade=value.minimum_grade,
        )

    @staticmethod
    def to_domain(model: SqlModelCoursePrerequisite) -> CoursePrerequisite:
        return CoursePrerequisite(
            course_id=str(model.course_id),
            prerequisite_course_id=str(model.prerequisite_course_id),
            minimum_grade=model.minimum_grade,
        )
