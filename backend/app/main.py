from typing import Any

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select, text

from app.api.ingest import router as ingest_router
from app.api.query import router as query_router
from app.config import get_settings
from app.database import get_sessionmaker, init_db
from app.models import Document, EvalRun, QueryLog

app = FastAPI(title="Document Intelligence Platform", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(ingest_router)
app.include_router(query_router)


@app.on_event("startup")
async def on_startup() -> None:
    settings = get_settings()
    from pathlib import Path

    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    await init_db()
    if not any(route.path == "/uploads" for route in app.routes):
        app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


async def _check_postgres() -> bool:
    try:
        async with get_sessionmaker()() as session:
            await session.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def _check_http(url: str) -> bool:
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(url)
        return response.status_code < 500
    except Exception:
        return False


@app.get("/health")
async def health() -> dict[str, str]:
    settings = get_settings()
    ollama = await _check_http(f"{settings.ollama_url}/api/tags")
    qdrant = await _check_http(f"{settings.qdrant_url}/readyz")
    postgres = await _check_postgres()
    return {
        "status": "ok" if all([ollama, qdrant, postgres]) else "degraded",
        "ollama": "connected" if ollama else "error",
        "qdrant": "connected" if qdrant else "error",
        "postgres": "connected" if postgres else "error",
    }


@app.get("/documents")
async def get_documents() -> list[dict[str, Any]]:
    async with get_sessionmaker()() as session:
        result = await session.execute(select(Document).order_by(Document.indexed_at.desc()))
        documents = result.scalars().all()
    return [
        {
            "id": str(doc.id),
            "filename": doc.filename,
            "doc_type": doc.doc_type,
            "author": doc.author,
            "doc_date": doc.doc_date.isoformat() if doc.doc_date else None,
            "total_pages": doc.total_pages,
            "status": doc.status,
            "indexed_at": doc.indexed_at.isoformat() if doc.indexed_at else None,
        }
        for doc in documents
    ]


@app.get("/metrics")
async def get_metrics() -> dict[str, Any]:
    async with get_sessionmaker()() as session:
        total_docs = await session.scalar(select(func.count(Document.id)))
        total_queries = await session.scalar(select(func.count(QueryLog.id)))
        latest_eval = await session.scalar(select(EvalRun).order_by(EvalRun.run_date.desc()).limit(1))
        latency_values = (
            await session.execute(select(QueryLog.latency_ms).order_by(QueryLog.created_at.desc()).limit(100))
        ).scalars().all()
    sorted_latencies = sorted(latency_values)
    p95_index = int((len(sorted_latencies) - 1) * 0.95) if sorted_latencies else 0
    latest_eval_payload = None
    if latest_eval:
        latest_eval_payload = {
            "faithfulness": latest_eval.faithfulness,
            "answer_relevancy": latest_eval.answer_relevancy,
            "context_precision": latest_eval.context_precision,
            "passed": latest_eval.passed,
            "run_date": latest_eval.run_date.isoformat() if latest_eval.run_date else None,
        }
    return {
        "total_docs": total_docs or 0,
        "total_queries": total_queries or 0,
        "latency_p95_ms": sorted_latencies[p95_index] if sorted_latencies else 0,
        "latest_eval": latest_eval_payload,
    }
