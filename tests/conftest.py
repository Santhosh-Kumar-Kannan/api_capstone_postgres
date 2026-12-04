"""Shared fixtures: every test gets its own empty database.

By default that is in-memory SQLite, so the tests need no database server.
Set TEST_DATABASE_URL to run the same tests against PostgreSQL instead; use a
database kept for tests only, because its tables are dropped after every test.
"""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# The app refuses to import without DATABASE_URL. The tests never use that
# engine (get_db is overridden below), so a placeholder is enough when there is no .env.
os.environ.setdefault("DATABASE_URL", "sqlite://")

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")


def enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:
    # SQLite ignores foreign keys unless this is switched on per connection.
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_test_engine():
    if TEST_DATABASE_URL:
        return create_engine(TEST_DATABASE_URL)
    # In-memory SQLite; StaticPool keeps one connection so all sessions see the same data.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    event.listen(engine, "connect", enable_sqlite_foreign_keys)  # behave like PostgreSQL
    return engine


@pytest.fixture
def session_factory():
    engine = create_test_engine()
    Base.metadata.drop_all(bind=engine)  # clear leftovers from an interrupted run
    Base.metadata.create_all(bind=engine)
    yield sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db(session_factory):
    """A session on the test database, for arranging data inside a test."""
    with session_factory() as session:
        yield session


@pytest.fixture
def client(session_factory):
    def override_get_db():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    # Not used as a context manager, so the app's lifespan (which creates
    # tables in the real database) never runs.
    yield TestClient(app)
    app.dependency_overrides.clear()
