import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routes import documents, search, conversations, auth
from services.vector_store import vector_store
from services import metrics_log
from db import init_db, SessionLocal
import db_models

logger = logging.getLogger("guidely.errors")

app = FastAPI()

init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(conversations.router)


# ---------------------------------------------------------------------------
# Structured error responses
#
# Every error the API returns -- whether raised explicitly as an
# HTTPException, thrown by request validation, or an unexpected exception --
# is normalized into the same JSON shape:
#   { "error": "<machine-readable code>", "message": "<human-readable>", "detail": "<optional>" }
# so the frontend (and anyone calling the API directly) only ever has to
# handle one error format.
# ---------------------------------------------------------------------------

_STATUS_CODE_LABELS = {
    400: "bad_request",
    401: "unauthorized",
    404: "not_found",
    409: "conflict",
    422: "unprocessable_entity",
    500: "internal_error",
    502: "upstream_unavailable",
}


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": _STATUS_CODE_LABELS.get(exc.status_code, "error"),
            "message": str(exc.detail),
            "detail": None,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    metrics_log.log_error("validation_error", detail=str(exc.errors()))
    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_error",
            "message": "The request was malformed or missing required fields.",
            "detail": str(exc.errors()),
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("unhandled exception on %s %s", request.method, request.url.path)
    metrics_log.log_error("unhandled_exception", detail=f"{type(exc).__name__}: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_error",
            "message": "Something went wrong processing your request.",
            "detail": None,
        },
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    """Real, queryable operational metrics -- backs every "Auto-logged"
    row in the README's Testing & Metrics table. Nothing here is
    hand-typed; it's all computed from the `metric_events` table that
    `services/metrics_log.py` writes to on every query, cache hit/miss,
    and failure."""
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
        "latency": metrics_log.latency_stats(),
        "embedding_cache": metrics_log.cache_stats(),
        "failures": metrics_log.error_stats(),
    }