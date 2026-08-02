from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
import aiofiles
import models
import os

app = FastAPI()


UPLOAD_DIR = Path("./data/sample-docs")
if os.environ["ENVIRONMENT"] == "production":
    UPLOAD_DIR = Path("./data/docs")

UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/upload", response_model=models.Document)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "No filename provided")

    doc_id = str(uuid4())
    path = UPLOAD_DIR / file.filename

    async with aiofiles.open(path, "wb") as buffer:
        while chunk := await file.read(1024 * 1024):
            await buffer.write(chunk)

    # TODO: if a doc with this id already exists in your index,
    # delete its old chunks/embeddings before re-indexing —
    # otherwise you'll get duplicate/stale search hits.
    
    return models.Document(
        id=doc_id,
        doc_name=file.filename,
        status=models.DocStatus.pending,
        chunks=0,
        updated_at=datetime.now(timezone.utc),
    )

@app.get("/list-docs")
def list_documents():
    pass 

@app.delete("/delete/{id}")
def delete_document():
    pass

@app.patch("/patch-doc/{id}")
def patch_document():
    pass

@app.put("/update-doc/{id}")
def replace_document():
    pass

@app.post("/reindex")
def reindex_docs():
    pass

@app.post("/ask")
async def ask_question():
    pass

@app.get("/metrics")
def metrics():
    pass