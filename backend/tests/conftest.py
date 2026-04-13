import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("POSTGRES_USER", "dip_user")
os.environ.setdefault("POSTGRES_PASSWORD", "dip_password")
os.environ.setdefault("POSTGRES_DB", "document_intelligence")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("QDRANT_URL", "http://localhost:6333")
os.environ.setdefault("OLLAMA_URL", "http://localhost:11434")
os.environ.setdefault("OLLAMA_LLM_MODEL", "mistral:7b")
os.environ.setdefault("OLLAMA_EMBED_MODEL", "nomic-embed-text")


@pytest.fixture
def sample_chunks() -> list[dict[str, object]]:
    return [
        {
            "text": "El contrato establece penalidades por incumplimiento y demoras de entrega.",
            "page_number": 5,
            "doc_name": "contrato_a.pdf",
            "doc_id": "doc-a",
            "score": 0.9,
        },
        {
            "text": "La rescisión anticipada requiere notificación por escrito.",
            "page_number": 7,
            "doc_name": "contrato_b.pdf",
            "doc_id": "doc-b",
            "score": 0.8,
        },
        {
            "text": "El plazo de pago será de treinta días corridos desde la factura.",
            "page_number": 9,
            "doc_name": "politica_pagos.pdf",
            "doc_id": "doc-c",
            "score": 0.7,
        },
        {
            "text": "Las partes deberán mantener confidencialidad durante la vigencia.",
            "page_number": 12,
            "doc_name": "nda.pdf",
            "doc_id": "doc-d",
            "score": 0.6,
        },
        {
            "text": "La renovación automática aplica salvo preaviso con sesenta días.",
            "page_number": 14,
            "doc_name": "contrato_c.pdf",
            "doc_id": "doc-e",
            "score": 0.5,
        },
    ]


@pytest.fixture
def sample_query() -> str:
    return "penalidades por incumplimiento"
