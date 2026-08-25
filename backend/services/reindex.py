import hashlib
from dataclasses import dataclass
from pathlib import Path

from services.extraction import UnsupportedFileType, extract_text
from services.chunks import chunk_text
from services.vector_store import vector_store
from services import metrics_log


@dataclass
class ReindexResult:
    chunks: int
    content_hash: str
    cache_hit: bool  # True  → embeddings were already up-to-date, Pinecone not called
                     # False → new embeddings were generated and upserted


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def reindex_document(
    doc_id: str,
    doc_name: str,
    path: Path,
    stored_hash: str | None = None,
) -> ReindexResult:
    """Extract, chunk, and (conditionally) re-embed a single document.

    If ``stored_hash`` matches the SHA-256 of the current extracted text the
    function returns immediately without touching Pinecone — a cache hit.
    Otherwise it deletes the old vectors and upserts fresh ones.

    Args:
        doc_id:       Stable identifier for the document.
        doc_name:     Human-readable filename, stored alongside each chunk.
        path:         Filesystem path to the source file.
        stored_hash:  The ``content_hash`` value last written to the DB for
                      this document (``None`` if the doc was never indexed).

    Returns:
        A :class:`ReindexResult` with the chunk count, the new hash, and a
        boolean indicating whether the cache was used.

    Raises:
        UnsupportedFileType: propagated from :func:`extract_text`.
        ValueError:           if the file contains no extractable text.
    """
    try:
        text = extract_text(path)      # raises UnsupportedFileType on bad suffix
    except UnsupportedFileType as e:
        metrics_log.log_error("unsupported_file_type", detail=str(e), doc_id=doc_id)
        raise
    except Exception as e:
        # pypdf / python-docx raise a variety of format-specific exceptions
        # (PdfReadError, PackageNotFoundError, etc.) when a file is
        # truncated or otherwise corrupted. Normalize all of these into a
        # single, clearly-labeled failure so the API layer can return a
        # clean 422 instead of leaking a library-specific stack trace.
        metrics_log.log_error("corrupted_file", detail=str(e), doc_id=doc_id)
        raise ValueError(f"'{doc_name}' could not be read — the file appears to be corrupted") from e

    if not text.strip():
        metrics_log.log_error("empty_extracted_text", detail=doc_name, doc_id=doc_id)
        raise ValueError(f"No extractable text found in '{doc_name}'")

    new_hash = _sha256(text)

    if stored_hash is not None and new_hash == stored_hash:
        # Content unchanged — retrieve the current chunk count from Pinecone
        # without re-embedding anything.
        current_chunks = vector_store.count_for_doc(doc_id)
        metrics_log.log_cache_hit(doc_id, current_chunks)
        return ReindexResult(chunks=current_chunks, content_hash=new_hash, cache_hit=True)

    # Content changed (or first index) — generate fresh embeddings.
    chunks = chunk_text(text)
    vector_store.delete(doc_id)
    vector_store.upsert(doc_id, doc_name, chunks)

    metrics_log.log_cache_miss(doc_id, len(chunks))
    return ReindexResult(chunks=len(chunks), content_hash=new_hash, cache_hit=False)