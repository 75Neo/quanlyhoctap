from collections.abc import Iterator

from sqlmodel import Session

from app.resources import ResourcesDependency


def get_session(resources: ResourcesDependency) -> Iterator[Session]:
    with Session(resources.database_engine) as session:
        yield session
