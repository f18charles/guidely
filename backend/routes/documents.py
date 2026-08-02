from datetime import datetime, timezone

from fastapi import APIRouter, File, HTTPException, UploadFile

import models.record as m
import storage.files as s
import services.extraction as e
import services.chunks as c
import services.embedding as em

router = APIRouter(prefix="/documents", tags=["documents"])

_registry: dict[str, m.Document] = {}

@router.post("/upload", response_model=m.Document)
async def upload_document(file: UploadFile = File(...)):
    doc_id = s.doc_id_for(file.filename)
    path = await s.save_upload(file)                    # storage/files.py

    text = e.extract_text(path)                          # services/extraction.py
    chunks = c.chunk_text(text)                           # services/chunking.py
    vectors = await em.embed_chunks(chunks)                 # services/embeddings.py

    vector_store.delete(doc_id)                          # purge old version
    vector_store.upsert(doc_id, chunks, vectors)

    return models.Document(
        id=doc_id,
        doc_name=file.filename,
        status=models.DocStatus.indexed,
        chunks=len(chunks),
        updated_at=datetime.now(timezone.utc),
    )
