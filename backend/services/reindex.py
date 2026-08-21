import hashlib
import logging
from dataclasses import dataclass
from pathlib import Path

from services.extraction import UnsupportedFileType, extract_text
from services.chunks import chunk_text
from services.vector_store import vector_store

logger = logging.getLogger(__name__)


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
    text = extract_text(path)      # raises UnsupportedFileType on bad suffix

    if not text.strip():
        raise ValueError(f"No extractable text found in '{doc_name}'")

    new_hash = _sha256(text)

    if stored_hash is not None and new_hash == stored_hash:
        # Content unchanged — retrieve the current chunk count from Pinecone
        # without re-embedding anything.
        current_chunks = vector_store.count_for_doc(doc_id)
        logger.info(
            "embedding cache hit  doc_id=%s  chunks=%d  hash=%.8s…",
            doc_id, current_chunks, new_hash,
        )
        return ReindexResult(chunks=current_chunks, content_hash=new_hash, cache_hit=True)

    # Content changed (or first index) — generate fresh embeddings.
    chunks = chunk_text(text)
    vector_store.delete(doc_id)
    vector_store.upsert(doc_id, doc_name, chunks)

    logger.info(
        "embedding cache miss  doc_id=%s  chunks=%d  hash=%.8s…",
        doc_id, len(chunks), new_hash,
    )
    return ReindexResult(chunks=len(chunks), content_hash=new_hash, cache_hit=False)