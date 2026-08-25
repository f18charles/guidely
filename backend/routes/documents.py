from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

import db_models
from db import get_db
from deps.auth_deps import get_current_user, require_admin
from models.record import Document, DocumentContent, DocumentUpdate, ReindexResult, DocStatus
from services.extraction import UnsupportedFileType, extract_text
from services.reindex import reindex_document
from services.vector_store import vector_store
from services import metrics_log
from storage.files import delete_file, doc_id_for, save_upload

EDITABLE_SUFFIXES = {".txt", ".md"}

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=Document)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db), _admin: db_models.User = Depends(require_admin)):
    if not file.filename:
        metrics_log.log_error("missing_file", detail="upload had no filename")
        raise HTTPException(400, "No file detected")
    
    doc_id = doc_id_for(file.filename)
    path = await save_upload(file)                    # storage/files.py

    row = db.get(db_models.Document, doc_id)
    stored_hash = row.content_hash if row else None

    try:
        result = reindex_document(doc_id, file.filename, path, stored_hash=stored_hash)
    except UnsupportedFileType as e:
        raise HTTPException(400, str(e))
    except ValueError as e:
        raise HTTPException(422, str(e))

    if row is None:
        row = db_models.Document(doc_id=doc_id)
        db.add(row)
    row.doc_name = file.filename
    row.status = DocStatus.indexed.value
    row.chunks = result.chunks
    row.content_hash = result.content_hash
    row.location = str(path)
    row.updated_at = datetime.now(timezone.utc)

    db.commit()

    return Document(
        id=doc_id,
        doc_name=file.filename,
        status=DocStatus.indexed,
        chunks=result.chunks,
        updated_at=row.updated_at,
    )

@router.get("", response_model=list[Document])
async def list_documents(db: Session = Depends(get_db), _user: db_models.User = Depends(get_current_user)):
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

@router.post("/reindex", response_model=ReindexResult)
async def reindex_all(db: Session = Depends(get_db), _admin: db_models.User = Depends(require_admin)):
    rows = db.query(db_models.Document).all()
    reindexed = 0
    failed: list[str] = []

    for row in rows:
        path = Path(row.location)
        try:
            if not path.exists():
                raise FileNotFoundError(f"Source file missing for '{row.doc_name}'")
            result = reindex_document(row.doc_id, row.doc_name, path, stored_hash=row.content_hash)
            row.status = DocStatus.indexed.value
            row.chunks = result.chunks
            row.content_hash = result.content_hash
            row.updated_at = datetime.now(timezone.utc)
            reindexed += 1
        except Exception:
            # one bad file (missing, corrupted, unsupported) shouldn't
            # abort the whole batch — mark it and move on
            row.status = DocStatus.error.value
            row.updated_at = datetime.now(timezone.utc)
            failed.append(row.doc_id)

    db.commit()
    return ReindexResult(reindexed=reindexed, failed=failed)

@router.get("/{doc_id}/chunks")
async def get_document_chunks(doc_id: str, db: Session = Depends(get_db), _user: db_models.User = Depends(get_current_user)):
    if db.get(db_models.Document, doc_id) is None:
        raise HTTPException(404, 'Doc not found')
    chunks = [m for m in vector_store.id_map if m["doc_id"] == doc_id]
    return {"doc_id": doc_id, "chunk_count":len(chunks), "chunks":chunks}

@router.get("/{doc_id}/content", response_model=DocumentContent)
async def get_document_content(doc_id: str, db: Session=Depends(get_db), _user: db_models.User = Depends(get_current_user)):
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
        editable=path.suffix.lower() in EDITABLE_SUFFIXES,
    )

@router.patch("/{doc_id}", response_model=Document)
async def update_document_content(doc_id: str, body: DocumentUpdate, db: Session = Depends(get_db), _admin: db_models.User = Depends(require_admin)):
    row = db.get(db_models.Document, doc_id)
    if row is None:
        raise HTTPException(404, "Doc not found")

    path = Path(row.location)
    if path.suffix.lower() not in EDITABLE_SUFFIXES:
        raise HTTPException(400, f"Inline edits aren't supported for '{path.suffix}' files")

    path.write_text(body.content, encoding="utf-8")

    try:
        result = reindex_document(doc_id, row.doc_name, path, stored_hash=row.content_hash)
    except UnsupportedFileType as e:
        raise HTTPException(400, str(e))
    except ValueError as e:
        raise HTTPException(422, str(e))

    row.status = DocStatus.indexed.value
    row.chunks = result.chunks
    row.content_hash = result.content_hash
    row.updated_at = datetime.now(timezone.utc)

    db.commit()

    return Document(
        id=row.doc_id,
        doc_name=row.doc_name,
        status=DocStatus.indexed,
        chunks=result.chunks,
        updated_at=row.updated_at,
    )

@router.post("/{doc_id}/replace", response_model=Document)
async def replace_document(doc_id: str, file: UploadFile = File(...), db: Session = Depends(get_db), _admin: db_models.User = Depends(require_admin)):
    row = db.get(db_models.Document, doc_id)
    if row is None:
        raise HTTPException(404, "Doc not found")
    if not file.filename:
        raise HTTPException(400, "No file detected")

    conflicting_id = doc_id_for(file.filename)
    if conflicting_id != doc_id and db.get(db_models.Document, conflicting_id) is not None:
        raise HTTPException(409, f"A document named '{file.filename}' already exists")

    old_path = Path(row.location)
    new_path = await save_upload(file)                 # storage/files.py

    # A replaced file always gets a fresh hash check against the old stored hash.
    try:
        result = reindex_document(doc_id, file.filename, new_path, stored_hash=row.content_hash)
    except UnsupportedFileType as e:
        raise HTTPException(400, str(e))
    except ValueError as e:
        raise HTTPException(422, str(e))

    if old_path != new_path:
        delete_file(old_path)                           # drop the superseded file

    row.doc_name = file.filename
    row.location = str(new_path)
    row.status = DocStatus.indexed.value
    row.chunks = result.chunks
    row.content_hash = result.content_hash
    row.updated_at = datetime.now(timezone.utc)

    db.commit()

    return Document(
        id=row.doc_id,
        doc_name=row.doc_name,
        status=DocStatus.indexed,
        chunks=result.chunks,
        updated_at=row.updated_at,
    )

@router.delete("/{doc_id}")
async def delete_document(doc_id:str, db: Session = Depends(get_db), _admin: db_models.User = Depends(require_admin)):
    row = db.get(db_models.Document, doc_id)
    if row is None:
        raise HTTPException(404, "Doc not found")
    
    vector_store.delete(doc_id)
    delete_file(Path(row.location))

    db.delete(row)
    db.commit()
    return {"deleted": doc_id}