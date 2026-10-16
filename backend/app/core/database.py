"""Database engine construction without connections or schema changes at import time."""

from sqlalchemy.engine import Engine, make_url
from sqlmodel import create_engine


def create_database_engine(database_url: str) -> Engine:
    url = make_url(database_url).set(drivername="postgresql+psycopg")
    return create_engine(url)
