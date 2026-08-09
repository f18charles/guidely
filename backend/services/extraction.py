from pathlib import Path
import re

from pypdf import PdfReader
import docx
from bs4 import BeautifulSoup


class UnsupportedFileType(Exception):
    """Raised when a file's extension has no registered extractor."""


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()

    match suffix:
        case ".pdf":
            raw = _extract_pdf(path)
        case ".docx":
            raw = _extract_docx(path)
        case ".html" | ".htm":
            raw = _extract_html(path)
        case ".txt" | ".md":
            raw = _extract_plain(path)
        case _:
            raise UnsupportedFileType("This file format is not supported. Use .pdf, .docx, .html, .htm, .txt, .md")

    return _normalize_whitespace(raw)


def _extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)


def _extract_docx(path: Path) -> str:
    document = docx.Document(str(path))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)


def _extract_html(path: Path) -> str:
    html = path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")

    # Strip elements that are layout/navigation noise, not content
    for tag in soup(["script", "style", "nav", "header", "footer", "noscript"]):
        tag.decompose()

    return soup.get_text(separator="\n")


def _extract_plain(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _normalize_whitespace(text: str) -> str:
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()