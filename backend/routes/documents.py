from datetime import datetime, timezone

from fastapi import APIRouter, File, HTTPException, UploadFile

import models.record as m
import storage.files as s
import services.extraction as e
import services.chunks as c
import services.embedding as em
import services.vector_store as vector_store
import models

router = APIRouter(prefix="/documents", tags=["documents"])

_registry: dict[str, m.Document] = {}

@router.post("/upload", response_model=m.Document)
async def upload_document(file: UploadFile = File(...)):
    doc_id = s.doc_id_for(file.filename)
    path = await s.save_upload(file)                    # storage/files.py

    text = e.extract_text(path)                          # services/extraction.py
    chunks = c.chunk_text(text)                           # services/chunking.py
    vectors = await em.embed_chunks(chunks)                 # services/embeddings.py

    vector_store.delete(doc_id)                          # remove old version
    vector_store.upsert(doc_id, chunks, vectors)

    return models.Document(
        id=doc_id,
        doc_name=file.filename,
        status=models.DocStatus.indexed,
        chunks=len(chunks),
        updated_at=datetime.now(timezone.utc),
    )

@router.get("", response_model=list[m.Document])
async def list_documents():
    return list(_registry.values())

@router.get("/{doc_id}/chunks")
async def get_document_chunks(doc_id: str):
    if doc_id not in _registry:
        raise HTTPException(404, 'Doc not found')
    chunks = [m for m in vector_store.id_map if m["doc_id"] == doc_id]
    return chunks

@router.delete("/{doc_id}")
async def delete_document(doc_id:str):
    document = _registry.pop(doc_id, None)
    if not document:
        raise HTTPException(404, "doc not found")
    vector_store.delete(doc_id)
    delete_document(document.doc_name)
    return {"deleted": doc_id}