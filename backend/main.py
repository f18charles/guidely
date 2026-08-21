from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import documents, search, conversations
from services.vector_store import vector_store
from db import init_db, SessionLocal
import db_models

app = FastAPI()

init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(search.router)
app.include_router(conversations.router)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/metrics")
async def metrics():
    doc_count = len({m["doc_id"] for m in vector_store.id_map})
    db = SessionLocal()
    try:
        queries_served = db.query(db_models.Chat).filter(db_models.Chat.type == "answer").count()
    finally:
        db.close()
    return {
        "docs": doc_count,
        "chunks": len(vector_store.id_map),
        "queries_served": queries_served,
    }