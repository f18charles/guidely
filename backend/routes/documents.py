from datetime import datetime, timezone

from fastapi import APIRouter, File, HTTPException, UploadFile

from models.record import *
from storage.files import doc_id_for, delete_file, save_upload
from services.extraction import extract_text, UnsupportedFileType
from services.chunks import chunk_text
from services.vector_store import vector_store
import models

router = APIRouter(prefix="/documents", tags=["documents"])

_registry: dict[str, Document] = {}

@router.post("/upload", response_model=Document)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "No file detected")
    
    doc_id = doc_id_for(file.filename)
    path = await save_upload(file)                    # storage/files.py

    try:
        text = extract_text(path)    
    except UnsupportedFileType as e:
        raise HTTPException(400, str(e))
                        
    chunks = chunk_text(text)              

    vector_store.delete(doc_id)                          # remove old version
    vector_store.upsert(doc_id, file.filename, chunks)

    document = models.Document(
        id=doc_id,
        doc_name=file.filename,
        status=models.DocStatus.indexed,
        chunks=len(chunks),
        updated_at=datetime.now(timezone.utc),
    )
    _registry[doc_id] = document
    return document

@router.get("", response_model=list[Document])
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