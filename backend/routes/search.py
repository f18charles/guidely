import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import db_models
import models.record as m
from db import get_db
from services.answer import generate_answer
from services.vector_store import vector_store as vs

router = APIRouter(prefix="/search", tags=["search"])

@router.post("/query", response_model=m.QueryResponse)
async def query(request: m.QueryRequest, db: Session = Depends(get_db)):
    stats = vs.index.describe_index_stats()
    if stats.get("total_vector_count", 0) == 0:
        raise HTTPException(404, "No documents have been indexed yet")

    start = time.perf_counter()

    matches = vs.search(request.question, top_k=request.top_k)
    answer = await generate_answer(request.question, matches)

    latency_ms = int((time.perf_counter() - start) * 1000)

    sources = [
        m.Source(
            doc_name=match["doc_name"],
            snippet=match["text"][:300],
            score=round(match["score"], 4),
        )
        for match in matches
    ]

    # persist the conversation in database
    conversation_id = str(uuid4())

    question_row = db_models.Chat(
        conversation_id = conversation_id,
        type="question",
        content=request.question,
    )
    db.add(question_row)

    answer_row = db_models.Chat(
        conversation_id = conversation_id,
        type = "answer",
        content = answer,
        latency_ms = latency_ms,
    )
    db.add(answer_row)
    db.flush()

    for match in matches:
        db.add(
            db_models.Source(
                chat_id=answer_row.id,
                doc_id=match.get("doc_id"),
                doc_name=match["doc_name"],
                snippet=match["text"][:300],
                score=match["score"],
            )
        )

    db.commit()

    return m.QueryResponse(
        query_id=str(uuid4()),
        answer=answer,
        sources=sources,
        latency_ms=latency_ms,
    )