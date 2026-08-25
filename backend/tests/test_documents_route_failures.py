import io
import os


def test_upload_corrupted_pdf_returns_structured_422(client, admin_headers):
    corrupted = b"%PDF-1.4\n" + os.urandom(200)
    resp = client.post(
        "/documents/upload",
        files={"file": ("broken.pdf", io.BytesIO(corrupted), "application/pdf")},
        headers=admin_headers,
    )
    assert resp.status_code == 422
    body = resp.json()
    assert set(body.keys()) == {"error", "message", "detail"}
    assert "corrupted" in body["message"].lower()


def test_upload_corrupted_docx_returns_structured_422(client, admin_headers):
    corrupted = b"not a real docx/zip package" * 5
    resp = client.post(
        "/documents/upload",
        files={"file": ("broken.docx", io.BytesIO(corrupted), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        headers=admin_headers,
    )
    assert resp.status_code == 422
    body = resp.json()
    assert "corrupted" in body["message"].lower()


def test_upload_unsupported_extension_returns_structured_400(client, admin_headers):
    resp = client.post(
        "/documents/upload",
        files={"file": ("notes.xyz", io.BytesIO(b"hello"), "application/octet-stream")},
        headers=admin_headers,
    )
    assert resp.status_code == 400
    body = resp.json()
    assert set(body.keys()) == {"error", "message", "detail"}


def test_upload_without_auth_returns_401(client):
    resp = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
    )
    assert resp.status_code == 401


def test_upload_as_reader_returns_403(client, reader_headers):
    resp = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
        headers=reader_headers,
    )
    assert resp.status_code == 403


def test_empty_question_returns_structured_422(client, admin_headers):
    resp = client.post("/search/query", json={"question": ""}, headers=admin_headers)
    assert resp.status_code == 422
    body = resp.json()
    assert body["error"] == "validation_error"


def test_query_without_auth_returns_401(client):
    resp = client.post("/search/query", json={"question": "does this need auth?"})
    assert resp.status_code == 401


def test_query_with_no_documents_indexed_returns_structured_404_or_502(client, admin_headers):
    # In a clean test DB with nothing indexed, /search/query should fail
    # cleanly rather than 500. Depending on whether PINECONE_API_KEY is a
    # real key in this environment, this surfaces either as "no docs
    # indexed" (404) or "index unavailable" (502) -- both are structured,
    # non-500 responses, which is what the spec requires.
    resp = client.post("/search/query", json={"question": "does this fail cleanly?"}, headers=admin_headers)
    assert resp.status_code in (404, 502)
    body = resp.json()
    assert set(body.keys()) == {"error", "message", "detail"}
