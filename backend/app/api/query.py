import json
import time
from typing import Any

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.generation.generator import OllamaStreamingGenerator
from app.generation.prompt_builder import PromptBuilder
from app.models import QueryLog
from app.retrieval.hybrid_search import HybridSearch

router = APIRouter(tags=["query"])


def _sse(payload: dict[str, Any]) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _sources_payload(chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "doc_name": chunk["doc_name"],
            "page_number": chunk["page_number"],
            "rerank_score": round(float(chunk.get("rerank_score", 0.0)), 4),
        }
        for chunk in chunks
    ]


@router.get("/query")
async def query_documents(q: str = Query(..., min_length=1), db: AsyncSession = Depends(get_db)) -> StreamingResponse:
    async def event_stream():
        started = time.perf_counter()
        first_token_ms: int | None = None
        chunks = await HybridSearch().search(q)
        sources = _sources_payload(chunks)
        yield _sse({"type": "sources", "data": sources})
        prompt = PromptBuilder().build(q, chunks)
        generator = OllamaStreamingGenerator()
        async for event in generator.generate(prompt):
            if event["type"] == "token":
                if first_token_ms is None:
                    first_token_ms = int((time.perf_counter() - started) * 1000)
                yield _sse(event)
            elif event["type"] == "done":
                break
        latency_ms = int((time.perf_counter() - started) * 1000)
        sources = [
            {
                "doc_name": chunk["doc_name"],
                "page_number": chunk["page_number"],
                "rerank_score": round(float(chunk.get("rerank_score", 0.0)), 4),
            }
            for chunk in chunks
        ]
        metrics = {
            "latency_ms": latency_ms,
            "ttft_ms": first_token_ms or latency_ms,
            "chunks_retrieved": len(chunks),
        }
        db.add(
            QueryLog(
                query_text=q,
                latency_ms=metrics["latency_ms"],
                time_to_first_token_ms=metrics["ttft_ms"],
                chunks_retrieved=metrics["chunks_retrieved"],
            )
        )
        await db.commit()
        yield _sse({"type": "sources", "data": sources})
        yield _sse({"type": "metrics", "data": metrics})
        yield _sse({"type": "done"})

    return StreamingResponse(event_stream(), media_type="text/event-stream")
