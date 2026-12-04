"""Database engine, session factory and declarative base."""

import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Where PostgreSQL is. Set the DATABASE_URL environment variable to override;
# the default reaches the `db` service from compose.yaml on this machine.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://capstone:capstone@127.0.0.1:5432/capstone",
)

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a session and closes it afterwards."""
    with SessionLocal() as db:
        yield db
