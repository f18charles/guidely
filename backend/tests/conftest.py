import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Must be set before `config` (and anything that imports it) is first
# imported, since Settings() reads the environment at import time.
os.environ.setdefault("DATABASE_URL", f"sqlite:///{BACKEND_DIR / 'tests' / 'test_guidely.db'}")
os.environ.setdefault("PINECONE_API_KEY", "test-key-unused-because-vector-store-is-lazy")
os.environ.setdefault("OPENROUTER_API_KEY", "test-key-unused-in-these-tests")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-do-not-use-in-production")

import pytest
from fastapi.testclient import TestClient

from db import init_db, SessionLocal
import db_models


@pytest.fixture(autouse=True)
def _clean_db():
    """Fresh tables for every test, so failure/cache-event assertions
    aren't polluted by earlier tests."""
    init_db()
    db = SessionLocal()
    try:
        # users first: registering an admin/reader per-test relies on the
        # table being empty so "first user becomes admin" is deterministic
        for table in (db_models.MetricEvent, db_models.Source, db_models.Chat, db_models.Conversation, db_models.Document, db_models.User):
            db.query(table).delete()
        db.commit()
    finally:
        db.close()
    yield


@pytest.fixture
def client():
    from main import app
    return TestClient(app)


@pytest.fixture
def admin_headers(client):
    """Registers a fresh user in the (now-empty) users table -- the first
    registration always becomes admin -- and returns an Authorization
    header for it."""
    resp = client.post("/auth/register", json={"username": "admin_user", "password": "correct-horse-1"})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def reader_headers(client, admin_headers):
    """Registers a second user (any registration after the first is a
    reader) and returns its Authorization header."""
    resp = client.post("/auth/register", json={"username": "reader_user", "password": "correct-horse-2"})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
