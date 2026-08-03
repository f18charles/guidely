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


# @app.get("/list-docs")
# def list_documents():
#     pass 

# @app.delete("/delete/{id}")
# def delete_document():
#     pass

# @app.patch("/patch-doc/{id}")
# def patch_document():
#     pass

# @app.put("/update-doc/{id}")
# def replace_document():
#     pass

# @app.post("/reindex")
# def reindex_docs():
#     pass

# @app.post("/ask")
# async def ask_question():
#     pass

@app.get("/metrics")
def metrics():
    pass