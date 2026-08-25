"""Centralized logging + metrics recording.

Every operationally-interesting event in the pipeline (a query being
answered, an embedding cache hit/miss during (re)indexing, or a failure of
any kind) is routed through this module. Each event is:

  1. Emitted to the standard Python `logging` module (so it shows up in
     server console / log files), AND
  2. Persisted as a `MetricEvent` row in SQLite, so it can be aggregated
     later by `/metrics` or the evaluation script — without needing to
     grep log files.

This is what makes the metrics in the README reproducible: every number
reported there is computed by querying this table (see
`backend/eval/benchmark.py` and `GET /metrics`), not hand-typed after an
ad-hoc manual test.
"""
from __future__ import annotations

import logging
from statistics import median
from typing import Iterable, Optional

from db import SessionLocal
import db_models

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger("guidely.metrics")


def _record(event_type: str, **fields) -> None:
    """Persist one MetricEvent row. Never raises -- logging must not be
    able to break the request it's observing."""
    db = SessionLocal()
    try:
        db.add(db_models.MetricEvent(event_type=event_type, **fields))
        db.commit()
    except Exception:  # pragma: no cover - logging must be best-effort
        logger.exception("failed to persist metric event type=%s", event_type)
        db.rollback()
    finally:
        db.close()


def log_query(latency_ms: int, doc_id: Optional[str] = None, detail: Optional[str] = None) -> None:
    logger.info("query answered  latency_ms=%d", latency_ms)
    _record("query", latency_ms=latency_ms, doc_id=doc_id, detail=detail)


def log_cache_hit(doc_id: str, chunks: int) -> None:
    logger.info("embedding cache HIT   doc_id=%s chunks=%d", doc_id, chunks)
    _record("cache_hit", doc_id=doc_id, detail=f"chunks={chunks}")


def log_cache_miss(doc_id: str, chunks: int) -> None:
    logger.info("embedding cache MISS  doc_id=%s chunks=%d", doc_id, chunks)
    _record("cache_miss", doc_id=doc_id, detail=f"chunks={chunks}")


def log_error(error_type: str, detail: str = "", doc_id: Optional[str] = None) -> None:
    logger.warning("failure  type=%s doc_id=%s detail=%s", error_type, doc_id, detail)
    _record("error", error_type=error_type, doc_id=doc_id, detail=detail)


# ---------------------------------------------------------------------------
# Aggregation helpers used by GET /metrics and the eval script
# ---------------------------------------------------------------------------

def percentile(values: list[int], pct: float) -> float:
    """Nearest-rank percentile. pct in [0, 100]. Returns 0.0 for empty input."""
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    k = (pct / 100) * (len(ordered) - 1)
    lo = int(k)
    hi = min(lo + 1, len(ordered) - 1)
    frac = k - lo
    return ordered[lo] + (ordered[hi] - ordered[lo]) * frac


def latency_stats() -> dict:
    db = SessionLocal()
    try:
        rows = (
            db.query(db_models.MetricEvent.latency_ms)
            .filter(db_models.MetricEvent.event_type == "query")
            .filter(db_models.MetricEvent.latency_ms.isnot(None))
            .all()
        )
        values = [r[0] for r in rows]
    finally:
        db.close()

    if not values:
        return {"count": 0, "median_ms": None, "p95_ms": None}

    return {
        "count": len(values),
        "median_ms": round(median(values), 1),
        "p95_ms": round(percentile(values, 95), 1),
    }


def cache_stats() -> dict:
    db = SessionLocal()
    try:
        hits = db.query(db_models.MetricEvent).filter(db_models.MetricEvent.event_type == "cache_hit").count()
        misses = db.query(db_models.MetricEvent).filter(db_models.MetricEvent.event_type == "cache_miss").count()
    finally:
        db.close()

    total = hits + misses
    hit_rate = round(100 * hits / total, 1) if total else None
    return {"hits": hits, "misses": misses, "hit_rate_pct": hit_rate}


def error_stats() -> dict:
    db = SessionLocal()
    try:
        rows = (
            db.query(db_models.MetricEvent.error_type, db_models.MetricEvent.id)
            .filter(db_models.MetricEvent.event_type == "error")
            .all()
        )
    finally:
        db.close()

    counts: dict[str, int] = {}
    for error_type, _id in rows:
        key = error_type or "unknown"
        counts[key] = counts.get(key, 0) + 1
    return {"total": len(rows), "by_type": counts}
