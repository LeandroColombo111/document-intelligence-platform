from typing import Any

from sentence_transformers import CrossEncoder


class CrossEncoderReranker:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2") -> None:
        self.model_name = model_name
        self._model: CrossEncoder | None = None

    @property
    def model(self) -> CrossEncoder:
        if self._model is None:
            self._model = CrossEncoder(self.model_name)
        return self._model

    def rerank(self, query: str, results: list[dict[str, Any]], top_n: int = 5) -> list[dict[str, Any]]:
        if not results:
            return []
        pairs = [(query, result["text"]) for result in results]
        scores = self.model.predict(pairs)
        enriched = []
        for result, score in zip(results, scores, strict=True):
            item = dict(result)
            item["rerank_score"] = float(score)
            enriched.append(item)
        return sorted(enriched, key=lambda item: item["rerank_score"], reverse=True)[:top_n]
