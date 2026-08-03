import time
from uuid import uuid4
from fastapi import APIRouter, HTTPException
import models.record as m
from services.answer import generate_answer
from services.embedding import embed_query
from services.vector_store import vector_store as vs

router = APIRouter(prefix="/search", tags=["search"])

@router.post("/query", response_model=m.QueryResponse)
async def query(request: m.QueryRequest):
    if vs.index.ntotal == 0:
        raise HTTPException(404, "no docs found")
    
    start = time.perf_counter()

    query_vectore = await embed_query(request.question)
    matches = vs.search(query_vectore, top_k=request.top_k)
    answer = await generate_answer(request.question, matches)

    latency_ms = int((time.perf_counter() - start) * 1000)

    sources = [
        m.Source(
            doc_name=m["doc_name"],
            snippet=m["text"][:300],
            score=round(m["score"], 4),
        )
        for m in matches
    ]

    return m.QueryResponse(
        query_id=str(uuid4()),
        answer=answer,
        sources=sources,
        latency_ms=latency_ms,
    )