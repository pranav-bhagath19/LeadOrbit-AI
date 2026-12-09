"""Pytest configuration: SQLite test database, dependency overrides."""

import os
import sys

# Force a local SQLite database for tests before the app imports.
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_leadorbit.db")
os.environ.setdefault("DEMO_MODE", "true")
os.environ.setdefault("SECRET_KEY", "test-secret")

sys.path.insert(0, os.path.dirname(__file__))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.database.session as dbsession  # noqa: E402
from app.database.session import SessionLocal, engine  # noqa: E402
from app.models import Base  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def create_test_schema():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    try:
        os.remove("./test_leadorbit.db")
    except OSError:
        pass


@pytest.fixture
def db():
    """A SQLAlchemy session bound to a transaction rolled back after the test.

    Monkeypatches SessionLocal so every get_db() call in endpoints returns a
    session sharing this connection/transaction.
    """
    connection = engine.connect()
    transaction = connection.begin()

    orig_sessionlocal = dbsession.SessionLocal
    dbsession.SessionLocal = lambda: SessionLocal(bind=connection)
    try:
        yield SessionLocal(bind=connection)
    finally:
        dbsession.SessionLocal = orig_sessionlocal
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db):
    with TestClient(app) as c:
        yield c
