# tests/backend_tests/conftest.py
# Fixtures for backend tests only. pytest also loads tests/conftest.py first,
# so the `user` fixture from there is available here too.
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from backend.core.database import Base, get_db
from backend.routers.recurring_transactions import router as recurring_router


@pytest.fixture
def db():
    """Same as `db` in tests/conftest.py, but safe to share with TestClient.

    TestClient runs each request in a worker thread. A plain in-memory SQLite
    engine gives every thread its own (empty) database, so requests wouldn't see
    the test's rows. StaticPool + check_same_thread=False keeps one shared
    connection for all threads.
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db):
    """A TestClient for the recurring-transactions endpoints, using the test db.

    Builds a small app with just that router rather than importing backend.main,
    so the background bill-check thread never starts during tests.
    """
    app = FastAPI()
    app.include_router(recurring_router)
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as c:
        yield c
