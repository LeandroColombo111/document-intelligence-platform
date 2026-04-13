import asyncio

import httpx

from app.config import get_settings


class OllamaEmbedder:
    def __init__(self, batch_size: int = 32) -> None:
        self.batch_size = batch_size

    async def embed(self, texts: list[str]) -> list[list[float]]:
        settings = get_settings()
        vectors: list[list[float]] = []
        async with httpx.AsyncClient(timeout=120.0) as client:
            for start in range(0, len(texts), self.batch_size):
                batch = texts[start : start + self.batch_size]
                batch_vectors = await asyncio.gather(
                    *[self._embed_one(client, settings.ollama_url, settings.ollama_embed_model, text) for text in batch]
                )
                vectors.extend(batch_vectors)
        return vectors

    @staticmethod
    async def _embed_one(client: httpx.AsyncClient, ollama_url: str, model: str, text: str) -> list[float]:
        response = await client.post(
            f"{ollama_url}/api/embeddings",
            json={"model": model, "prompt": text},
        )
        response.raise_for_status()
        embedding = response.json().get("embedding")
        if not isinstance(embedding, list):
            raise RuntimeError("Ollama no devolvió un vector de embeddings válido.")
        return [float(value) for value in embedding]
