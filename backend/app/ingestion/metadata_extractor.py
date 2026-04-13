import json
from datetime import date
from typing import Any

import httpx

from app.config import get_settings

METADATA_PROMPT = """Analizá el siguiente fragmento de documento y respondé SOLO con
un JSON válido sin explicaciones ni markdown, con estas claves:
doc_type (contrato/manual/política/otro),
author (string o null),
doc_date (formato YYYY-MM-DD o null),
summary (máximo 2 oraciones).

Fragmento:
{text}"""


DEFAULT_METADATA = {
    "doc_type": "otro",
    "author": None,
    "doc_date": None,
    "summary": "",
}


class MetadataExtractor:
    async def extract(self, text_sample: str) -> dict[str, Any]:
        settings = get_settings()
        prompt = METADATA_PROMPT.format(text=text_sample[:5000])
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{settings.ollama_url}/api/generate",
                    json={
                        "model": settings.ollama_llm_model,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json",
                    },
                )
                response.raise_for_status()
            payload = response.json()
            raw_text = payload.get("response", "{}")
            parsed = json.loads(raw_text)
            return self._normalize(parsed)
        except Exception:
            return dict(DEFAULT_METADATA)

    @staticmethod
    def _normalize(payload: dict[str, Any]) -> dict[str, Any]:
        doc_type = payload.get("doc_type") if payload.get("doc_type") in {"contrato", "manual", "política", "otro"} else "otro"
        doc_date = payload.get("doc_date")
        if doc_date:
            try:
                date.fromisoformat(str(doc_date))
            except ValueError:
                doc_date = None
        return {
            "doc_type": doc_type,
            "author": payload.get("author") if payload.get("author") else None,
            "doc_date": doc_date,
            "summary": payload.get("summary") or "",
        }
