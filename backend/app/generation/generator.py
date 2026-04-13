import json
from collections.abc import AsyncGenerator
from typing import Any

import httpx

from app.config import get_settings


class OllamaStreamingGenerator:
    async def generate(self, prompt: str) -> AsyncGenerator[dict[str, Any], None]:
        settings = get_settings()
        try:
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream(
                    "POST",
                    f"{settings.ollama_url}/api/generate",
                    json={
                        "model": settings.ollama_llm_model,
                        "prompt": prompt,
                        "stream": True,
                        "options": {"num_predict": 96, "temperature": 0.1},
                    },
                ) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        payload = json.loads(line)
                        if payload.get("done"):
                            yield {"type": "done"}
                            return
                        token = payload.get("response")
                        if token:
                            yield {"type": "token", "content": token}
            yield {"type": "done"}
        except httpx.ConnectError as exc:
            raise RuntimeError("No se pudo conectar con Ollama. Verificá que el servicio esté activo en OLLAMA_URL.") from exc
