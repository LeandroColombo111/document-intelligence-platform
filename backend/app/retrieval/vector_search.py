from typing import Any

import httpx

from app.config import get_settings
from app.ingestion.embedder import OllamaEmbedder


class VectorSearch:
    def __init__(self) -> None:
        self.embedder = OllamaEmbedder()

    async def search(self, query: str, top_k: int = 20) -> list[dict[str, Any]]:
        settings = get_settings()
        query_vector = (await self.embedder.embed([query]))[0]
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{settings.qdrant_url}/collections/{settings.qdrant_collection}/points/search",
                json={"vector": query_vector, "limit": top_k, "with_payload": True},
            )
            if response.status_code == 404:
                return []
            response.raise_for_status()
        results = response.json().get("result", [])
        return [self._format_result(item) for item in results]

    @staticmethod
    def _format_result(item: dict[str, Any]) -> dict[str, Any]:
        payload = item.get("payload") or {}
        return {
            "text": payload.get("text", ""),
            "page_number": int(payload.get("page_number") or 1),
            "doc_name": payload.get("doc_name", ""),
            "doc_id": payload.get("doc_id", ""),
            "score": float(item.get("score") or 0.0),
        }
