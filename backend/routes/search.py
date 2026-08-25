import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import db_models
import models.record as m
from db import get_db
from services.answer import LLMUnavailableError, generate_answer
from services.vector_store import vector_store as vs
from services import metrics_log
from deps.auth_deps import get_current_user

router = APIRouter(prefix="/search", tags=["search"])

@router.post("/query", response_model=m.QueryResponse)
async def query(request: m.QueryRequest, db: Session = Depends(get_db), user: db_models.User = Depends(get_current_user)):
    try:
        stats = vs.index.describe_index_stats()
    except Exception as e:
        metrics_log.log_error("vector_store_unavailable", detail=str(e))
        raise HTTPException(502, "Search index is temporarily unavailable") from e

    if stats.get("total_vector_count", 0) == 0:
        metrics_log.log_error("no_results_found", detail="index is empty")
        raise HTTPException(404, "No documents have been indexed yet")

    # resolve the conversation this turn belongs to, or start a new one
    if request.conversation_id:
        conversation = (
            db.query(db_models.Conversation).filter(
                db_models.Conversation.id == request.conversation_id,
                db_models.Conversation.user_id == user.id,
            ).first()
        )
        if conversation is None:
            raise HTTPException(404, "Conversation not found")
    else:
        print(user.id)
        conversation = db_models.Conversation(
            id=str(uuid4()),
            user_id=user.id,
            title=request.question[:60],
        )
        db.add(conversation)

    start = time.perf_counter()

    matches = vs.search(request.question, top_k=request.top_k)
    if not matches:
        metrics_log.log_error("no_results_found", detail=request.question)

    try:
        answer = await generate_answer(request.question, matches)
    except LLMUnavailableError as e:
        raise HTTPException(502, str(e)) from e

    latency_ms = int((time.perf_counter() - start) * 1000)
    metrics_log.log_query(latency_ms, detail=request.question[:120])

    sources = [
        m.Source(
            doc_name=match["doc_name"],
            snippet=match["text"][:300],
            score=round(match["score"], 4),
        )
        for match in matches
    ]

    # persist the the conversation in database
    question_row = db_models.Chat(
        conversation_id = conversation.id,
        user_id = user.id,
        type="question",
        content=request.question,
    )
    db.add(question_row)

    answer_row = db_models.Chat(
        conversation_id = conversation.id,
        user_id = user.id,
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

    conversation.updated_at = db_models.utcnow()
    db.commit()

    return m.QueryResponse(
        query_id=str(uuid4()),
        conversation_id=conversation.id,
        answer=answer,
        sources=sources,
        latency_ms=latency_ms,
    )