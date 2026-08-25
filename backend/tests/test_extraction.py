import os

import pytest

from services.extraction import UnsupportedFileType, extract_text


def test_corrupted_pdf_raises(tmp_path):
    """A file with a PDF header but a truncated/garbage body should fail
    extraction with a clear exception, not silently return empty text or
    crash the process."""
    bad_pdf = tmp_path / "broken.pdf"
    bad_pdf.write_bytes(b"%PDF-1.4\n" + os.urandom(200))

    with pytest.raises(Exception):
        extract_text(bad_pdf)


def test_corrupted_docx_raises(tmp_path):
    """A .docx file that isn't actually a valid zip/OOXML package should
    fail extraction with a clear exception."""
    bad_docx = tmp_path / "broken.docx"
    bad_docx.write_bytes(b"this is not a docx or zip file at all " * 5)

    with pytest.raises(Exception):
        extract_text(bad_docx)


def test_unsupported_extension_raises_typed_error(tmp_path):
    f = tmp_path / "notes.xyz"
    f.write_text("hello world")

    with pytest.raises(UnsupportedFileType):
        extract_text(f)


def test_valid_txt_extracts_cleanly(tmp_path):
    f = tmp_path / "notes.txt"
    f.write_text("Hello   world\n\n\n\nSecond paragraph.")

    text = extract_text(f)
    assert "Hello world" in text
    assert "Second paragraph." in text
