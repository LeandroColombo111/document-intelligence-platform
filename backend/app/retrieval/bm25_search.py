import pickle
import re
from pathlib import Path
from typing import Any

from rank_bm25 import BM25Okapi

from app.config import get_settings


TOKEN_PATTERN = re.compile(r"\w+", re.UNICODE)


class BM25Search:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.index_path = Path(self.settings.bm25_index_path)
        self.bm25: BM25Okapi | None = None
        self.chunks: list[dict[str, Any]] = []

    def build_index(self, chunks: list[dict[str, Any]]) -> None:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        tokenized = [self._tokenize(chunk["text"]) for chunk in chunks]
        self.bm25 = BM25Okapi(tokenized) if tokenized else None
        self.chunks = chunks
        with self.index_path.open("wb") as file:
            pickle.dump({"bm25": self.bm25, "chunks": self.chunks}, file)

    def load_index(self) -> None:
        if not self.index_path.exists():
            self.bm25 = None
            self.chunks = []
            return
        with self.index_path.open("rb") as file:
            payload = pickle.load(file)
        self.bm25 = payload["bm25"]
        self.chunks = payload["chunks"]

    def search(self, query: str, top_k: int = 20) -> list[dict[str, Any]]:
        if self.bm25 is None:
            self.load_index()
        if self.bm25 is None or not self.chunks:
            return []
        scores = self.bm25.get_scores(self._tokenize(query))
        ranked = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)[:top_k]
        results: list[dict[str, Any]] = []
        for index, score in ranked:
            chunk = dict(self.chunks[index])
            chunk["score"] = float(score)
            results.append(chunk)
        return results

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return [token.lower() for token in TOKEN_PATTERN.findall(text)]
