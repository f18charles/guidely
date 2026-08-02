from fastapi import FastAPI
from models import *

app = FastAPI()


@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/upload")
def upload_document():
    return 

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