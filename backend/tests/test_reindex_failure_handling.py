import os

import pytest

import db_models
from db import SessionLocal
from services.reindex import reindex_document
from services.extraction import UnsupportedFileType


def test_corrupted_pdf_is_wrapped_and_logged(tmp_path):
    bad_pdf = tmp_path / "broken.pdf"
    bad_pdf.write_bytes(b"%PDF-1.4\n" + os.urandom(200))

    with pytest.raises(ValueError, match="corrupted"):
        reindex_document("doc-pdf-1", "broken.pdf", bad_pdf, stored_hash=None)

    db = SessionLocal()
    try:
        rows = (
            db.query(db_models.MetricEvent)
            .filter(db_models.MetricEvent.event_type == "error")
            .filter(db_models.MetricEvent.error_type == "corrupted_file")
            .all()
        )
        assert len(rows) == 1
        assert rows[0].doc_id == "doc-pdf-1"
    finally:
        db.close()


def test_corrupted_docx_is_wrapped_and_logged(tmp_path):
    bad_docx = tmp_path / "broken.docx"
    bad_docx.write_bytes(b"not a real docx package" * 5)

    with pytest.raises(ValueError, match="corrupted"):
        reindex_document("doc-docx-1", "broken.docx", bad_docx, stored_hash=None)

    db = SessionLocal()
    try:
        rows = (
            db.query(db_models.MetricEvent)
            .filter(db_models.MetricEvent.event_type == "error")
            .filter(db_models.MetricEvent.error_type == "corrupted_file")
            .all()
        )
        assert len(rows) == 1
        assert rows[0].doc_id == "doc-docx-1"
    finally:
        db.close()


def test_unsupported_extension_raises_and_logs(tmp_path):
    f = tmp_path / "notes.xyz"
    f.write_text("hello")

    with pytest.raises(UnsupportedFileType):
        reindex_document("doc-xyz-1", "notes.xyz", f, stored_hash=None)

    db = SessionLocal()
    try:
        rows = (
            db.query(db_models.MetricEvent)
            .filter(db_models.MetricEvent.event_type == "error")
            .filter(db_models.MetricEvent.error_type == "unsupported_file_type")
            .all()
        )
        assert len(rows) == 1
    finally:
        db.close()


def test_empty_file_raises_and_logs(tmp_path):
    f = tmp_path / "empty.txt"
    f.write_text("   \n\n  ")  # whitespace only -> no extractable text

    with pytest.raises(ValueError, match="No extractable text"):
        reindex_document("doc-empty-1", "empty.txt", f, stored_hash=None)

    db = SessionLocal()
    try:
        rows = (
            db.query(db_models.MetricEvent)
            .filter(db_models.MetricEvent.event_type == "error")
            .filter(db_models.MetricEvent.error_type == "empty_extracted_text")
            .all()
        )
        assert len(rows) == 1
    finally:
        db.close()
