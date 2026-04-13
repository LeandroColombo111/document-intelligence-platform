import asyncio
from typing import Any

from app.retrieval.bm25_search import BM25Search
from app.retrieval.reranker import CrossEncoderReranker
from app.retrieval.vector_search import VectorSearch


def rrf_merge(vector_results: list[dict[str, Any]], bm25_results: list[dict[str, Any]], k: int = 60) -> list[dict[str, Any]]:
    # Reciprocal Rank Fusion suma 1 / (k + rank) por fuente para favorecer resultados bien rankeados en ambas listas.
    merged: dict[str, dict[str, Any]] = {}
    for result_set in (vector_results, bm25_results):
        for rank, result in enumerate(result_set, start=1):
            key = f"{result.get('doc_id')}:{result.get('page_number')}:{result.get('text')[:160]}"
            if key not in merged:
                item = dict(result)
                item["rrf_score"] = 0.0
                merged[key] = item
            merged[key]["rrf_score"] += 1 / (k + rank)
    return sorted(merged.values(), key=lambda item: item["rrf_score"], reverse=True)


class HybridSearch:
    def __init__(self) -> None:
        self.vector_search = VectorSearch()
        self.bm25_search = BM25Search()
        self.reranker = CrossEncoderReranker()

    async def search(self, query: str) -> list[dict[str, Any]]:
        vector_task = asyncio.create_task(self.vector_search.search(query, top_k=20))
        bm25_task = asyncio.to_thread(self.bm25_search.search, query, 20)
        vector_results, bm25_results = await asyncio.gather(vector_task, bm25_task)
        fused = rrf_merge(vector_results, bm25_results)
        reranked = await asyncio.to_thread(self.reranker.rerank, query, fused, 5)
        return reranked[:5]
