from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from pathlib import Path

import db_models
from config import settings
from db import get_db
from models.record import Document, DocStatus, DocumentContent, DocumentUpdate
from services.chunks import chunk_text
from services.extraction import extract_text, UnsupportedFileType
from services.vector_store import vector_store
from services.reindex import reindex_document
from storage.files import delete_file, doc_id_for, save_upload

EDITABLE_SUFFIXES = {'.txt', ".md"}

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=Document)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename:
        raise HTTPException(400, "No file detected")
    
    doc_id = doc_id_for(file.filename)
    path = await save_upload(file)                    # storage/files.py

    chunk_count = reindex_document(doc_id, file.filename, path)

    row = db.get(db_models.Document, doc_id)
    if row is None:
        row = db_models.Document(doc_id = doc_id)
        db.add(row)
    row.doc_name = file.filename
    row.status = DocStatus.indexed.value
    row.chunks = len(chunk_count)
    row.location = str(path)
    row.updated_at = datetime.now(timezone.utc)

    db.commit()

    return Document(
        id=doc_id,
        doc_name=file.filename,
        status=DocStatus.indexed,
        chunks=len(chunk_count),
        updated_at=datetime.now(timezone.utc),
    )

@router.get("", response_model=list[Document])
async def list_documents(db: Session = Depends(get_db)):
    rows = db.query(db_models.Document).all()
    return [
        Document(
            id=r.doc_id,
            doc_name=r.doc_name,
            status=r.status,
            chunks=r.chunks,
            updated_at=r.updated_at,
        )
        for r in rows
    ]

@router.get("/{doc_id}/chunks")
async def get_document_chunks(doc_id: str, db: Session = Depends(get_db)):
    if db.get(db_models.Document, doc_id) is None:
        raise HTTPException(404, 'Doc not found')
    chunks = [m for m in vector_store.id_map if m["doc_id"] == doc_id]
    return {"doc_id": doc_id, "chunk_count":len(chunks), "chunks":chunks}

@router.get("/{doc_id}/content", response_model=DocumentContent)
async def get_document_content(doc_id: str, db: Session=Depends(get_db)):
    row = db.get(db_models.Document, doc_id)
    if row is None:
        raise HTTPException(404, "Doc not found")
    
    path = Path(row.location)
    if not path.exists():
        raise HTTPException(404, f"Source file for {row.doc_name} is missing")
    
    try:
        text = extract_text(path)
    except UnsupportedFileType as e:
        raise HTTPException(400, str(e))
    
    return DocumentContent(
        content=text,
        editable=path.suffix.lower() in EDITABLE_SUFFIXES
    )

@router.delete("/{doc_id}")
async def delete_document(doc_id:str, db: Session = Depends(get_db)):
    row = db.get(db_models.Document, doc_id)
    if row is None:
        raise HTTPException(404, "Doc not found")
    
    vector_store.delete(doc_id)
    delete_file(settings.upload_dir / row.doc_name)

    db.delete(row)
    db.commit()
    return {"deleted": doc_id}