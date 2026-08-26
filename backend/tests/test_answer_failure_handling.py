import pytest

import db_models
from db import SessionLocal
from services.answer import LLMUnavailableError, generate_answer
from config import settings


@pytest.mark.anyio
async def test_missing_api_key_raises_and_logs(monkeypatch):
    """Spec explicitly calls out 'missing model key' as a failure case to
    test. generate_answer() should refuse to call the provider at all
    when no key is configured, raise a typed error the route can turn
    into a clean HTTP response, and log it -- not attempt a network call
    that would hang or surface as an unhandled 500."""
    monkeypatch.setattr(settings, "openrouter_api_key", "")

    with pytest.raises(LLMUnavailableError, match="missing API key"):
        await generate_answer("does this fail cleanly?", matches=[{"doc_name": "faq.txt", "text": "some context"}])

    db = SessionLocal()
    try:
        rows = (
            db.query(db_models.MetricEvent)
            .filter(db_models.MetricEvent.event_type == "error")
            .filter(db_models.MetricEvent.error_type == "llm_missing_api_key")
            .all()
        )
        assert len(rows) == 1
    finally:
        db.close()


def test_query_with_missing_api_key_returns_structured_502(client, admin_headers, monkeypatch):
    """Route-level check: with no documents indexed the query already
    404s before reaching the LLM, so this asserts what the route does
    when generate_answer's LLMUnavailableError is the failure -- callers
    should still see a clean, structured non-500 response."""
    from routes import search as search_route

    class _FakeIndex:
        def describe_index_stats(self):
            return {"total_vector_count": 1}

    class _FakeVectorStoreImpl:
        index = _FakeIndex()

        def search(self, query_text, top_k=5):
            return [{"doc_id": "doc-1", "doc_name": "faq.txt", "text": "context", "score": 0.9}]

    # `search_route.vs` is a _LazyVectorStore; setting `_impl` directly
    # bypasses the real (network-backed) VectorStore construction that
    # `.index`/`.search` attribute access would otherwise trigger.
    monkeypatch.setattr(search_route.vs, "_impl", _FakeVectorStoreImpl())

    async def fake_generate_answer(question, matches):
        raise LLMUnavailableError("LLM provider is not configured (missing API key)")

    monkeypatch.setattr(search_route, "generate_answer", fake_generate_answer)

    resp = client.post("/search/query", json={"question": "does this fail cleanly?"}, headers=admin_headers)

    assert resp.status_code == 502
    body = resp.json()
    assert set(body.keys()) == {"error", "message", "detail"}