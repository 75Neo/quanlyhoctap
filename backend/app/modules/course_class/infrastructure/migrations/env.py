from logging.config import fileConfig

from alembic import context
from sqlalchemy import MetaData, create_engine, pool
from sqlalchemy.engine import make_url
from sqlmodel import SQLModel

from app.core.config import app_config
from app.modules.course_class.infrastructure.persistence.models import (
    SqlModelAttendance,
    SqlModelClassSchedule,
    SqlModelClassSession,
    SqlModelCourseClass,
    SqlModelExamSchedule,
    SqlModelLessonPeriod,
    SqlModelRoom,
    SqlModelTeachingAssignment,
)

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = MetaData()
for model in (
    SqlModelAttendance,
    SqlModelCourseClass,
    SqlModelTeachingAssignment,
    SqlModelRoom,
    SqlModelLessonPeriod,
    SqlModelClassSchedule,
    SqlModelClassSession,
    SqlModelExamSchedule,
):
    SQLModel.metadata.tables[model.__tablename__].to_metadata(target_metadata)

version_table = config.get_main_option("version_table", "alembic_version_course_class")
database_url = make_url(str(app_config.database_url)).set(
    drivername="postgresql+psycopg"
)


def include_name(name, type_, parent_names):
    if type_ == "table":
        return parent_names["schema_qualified_table_name"] in target_metadata.tables
    return True


def run_migrations_offline() -> None:
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        version_table=version_table,
        include_name=include_name,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(database_url, poolclass=pool.NullPool)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
                version_table=version_table,
                include_name=include_name,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
