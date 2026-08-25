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

import pytest

from db import init_db, SessionLocal
import db_models


@pytest.fixture(autouse=True)
def _clean_db():
    """Fresh tables for every test, so failure/cache-event assertions
    aren't polluted by earlier tests."""
    init_db()
    db = SessionLocal()
    try:
        for table in (db_models.MetricEvent, db_models.Source, db_models.Chat, db_models.Conversation, db_models.Document):
            db.query(table).delete()
        db.commit()
    finally:
        db.close()
    yield
