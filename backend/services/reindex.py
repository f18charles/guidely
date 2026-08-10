from pathlib import Path
from fastapi import HTTPException
from services.extraction import extract_text, UnsupportedFileType
from services.chunks import chunk_text
from services.vector_store import vector_store

def reindex_document(doc_id:str, doc_name:str, path: Path) -> int:
    # extract, chunk and re-embed a single document
    try:
        text = extract_text(path)
    except UnsupportedFileType as e:
        raise HTTPException(400, str(e))
    
    if not text.strip():
        raise HTTPException(422, f"No extractable text found in {doc_name}")
    
    chunks = chunk_text(text)
    
    vector_store.delete(doc_id)
    vector_store.upsert(doc_id, doc_name, chunks)

    return len(chunks)