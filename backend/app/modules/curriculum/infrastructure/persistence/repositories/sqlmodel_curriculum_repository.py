from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session, select

from app.modules.curriculum.domain.entities import Curriculum
from app.modules.curriculum.domain.repositories import CurriculumRepository
from app.modules.curriculum.infrastructure.persistence.mappers import (
    SqlModelCurriculumMapper,
)
from app.modules.curriculum.infrastructure.persistence.models import SqlModelCurriculum


class SqlModelCurriculumRepository(CurriculumRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_code(self, code: str) -> Curriculum | None:
        record = self.session.exec(
            select(SqlModelCurriculum).where(SqlModelCurriculum.code == code)
        ).first()
        return (
            SqlModelCurriculumMapper.to_domain(record) if record is not None else None
        )

    def add(self, curriculum: Curriculum) -> Curriculum | None:
        record = SqlModelCurriculumMapper.to_model(curriculum)
        try:
            self.session.add(record)
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            if (
                getattr(getattr(error.orig, "diag", None), "constraint_name", None)
                == "uq_curriculum_code"
            ):
                return None
            raise
        except SQLAlchemyError:
            self.session.rollback()
            raise

        self.session.refresh(record)
        return SqlModelCurriculumMapper.to_domain(record)
