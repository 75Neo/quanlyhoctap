from app.modules.curriculum.domain.entities import Curriculum
from app.modules.curriculum.infrastructure.persistence.models import SqlModelCurriculum
from app.shared.persistence import from_persisted


class SqlModelCurriculumMapper:
    @staticmethod
    def to_model(curriculum: Curriculum) -> SqlModelCurriculum:
        return SqlModelCurriculum.model_validate(curriculum, from_attributes=True)

    @staticmethod
    def to_domain(model: SqlModelCurriculum) -> Curriculum:
        return from_persisted(
            Curriculum(
                id=str(model.id),
                code=model.code,
                name=model.name,
                version_no=model.version_no,
                total_credits=model.total_credits,
                status=model.status,
                created_at=model.created_at,
                updated_at=model.updated_at,
            ).validate()
        )
