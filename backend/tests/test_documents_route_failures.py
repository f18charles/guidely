import io
import os

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_upload_corrupted_pdf_returns_structured_422():
    corrupted = b"%PDF-1.4\n" + os.urandom(200)
    resp = client.post(
        "/documents/upload",
        files={"file": ("broken.pdf", io.BytesIO(corrupted), "application/pdf")},
    )
    assert resp.status_code == 422
    body = resp.json()
    assert set(body.keys()) == {"error", "message", "detail"}
    assert "corrupted" in body["message"].lower()


def test_upload_corrupted_docx_returns_structured_422():
    corrupted = b"not a real docx/zip package" * 5
    resp = client.post(
        "/documents/upload",
        files={"file": ("broken.docx", io.BytesIO(corrupted), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert resp.status_code == 422
    body = resp.json()
    assert "corrupted" in body["message"].lower()


def test_upload_unsupported_extension_returns_structured_400():
    resp = client.post(
        "/documents/upload",
        files={"file": ("notes.xyz", io.BytesIO(b"hello"), "application/octet-stream")},
    )
    assert resp.status_code == 400
    body = resp.json()
    assert set(body.keys()) == {"error", "message", "detail"}


def test_empty_question_returns_structured_422():
    resp = client.post("/search/query", json={"question": ""})
    assert resp.status_code == 422
    body = resp.json()
    assert body["error"] == "validation_error"


def test_query_with_no_documents_indexed_returns_structured_404_or_502():
    # In a clean test DB with nothing indexed, /search/query should fail
    # cleanly rather than 500. Depending on whether PINECONE_API_KEY is a
    # real key in this environment, this surfaces either as "no docs
    # indexed" (404) or "index unavailable" (502) -- both are structured,
    # non-500 responses, which is what the spec requires.
    resp = client.post("/search/query", json={"question": "does this fail cleanly?"})
    assert resp.status_code in (404, 502)
    body = resp.json()
    assert set(body.keys()) == {"error", "message", "detail"}
