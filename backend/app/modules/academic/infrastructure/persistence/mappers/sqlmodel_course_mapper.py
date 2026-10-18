from uuid import UUID

from app.modules.academic.domain.entities import Course
from app.modules.academic.infrastructure.persistence.models import SqlModelCourse
from app.shared.persistence import from_persisted


class SqlModelCourseMapper:
    @staticmethod
    def to_model(course: Course) -> SqlModelCourse:
        return SqlModelCourse(
            id=UUID(course.id),
            code=course.code,
            name=course.name,
            credits=course.credits,
            description=course.description,
            status=course.status,
            created_at=course.created_at,
            updated_at=course.updated_at,
        )

    @staticmethod
    def to_domain(model: SqlModelCourse) -> Course:
        return from_persisted(
            Course(
                id=str(model.id),
                code=model.code,
                name=model.name,
                credits=model.credits,
                description=model.description,
                status=model.status,
                created_at=model.created_at,
                updated_at=model.updated_at,
            ).validate()
        )
