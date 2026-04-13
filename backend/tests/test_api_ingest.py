from collections.abc import AsyncGenerator

from fastapi.testclient import TestClient

from app.api.ingest import get_db
from app.ingestion.indexer import DocumentIndexer, NoExtractableTextError
from app.main import app


class FakeSession:
    async def scalar(self, _statement: object) -> object | None:
        return None


async def override_get_db() -> AsyncGenerator[FakeSession, None]:
    yield FakeSession()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_ingest_rejects_non_pdf() -> None:
    response = client.post("/ingest", files={"file": ("notas.txt", b"texto", "text/plain")})

    assert response.status_code == 400


def test_status_endpoint_returns_valid_status() -> None:
    response = client.get("/ingest/00000000-0000-0000-0000-000000000000/status")

    assert response.status_code == 404 or "status" in response.json()


def test_ingest_rejects_pdf_without_extractable_text(monkeypatch) -> None:
    async def raise_no_text(self: DocumentIndexer, file_path: object, db: object) -> dict[str, object]:
        raise NoExtractableTextError("No se pudo extraer texto del PDF.")

    monkeypatch.setattr(DocumentIndexer, "index", raise_no_text)

    response = client.post("/ingest", files={"file": ("scan.pdf", b"%PDF-1.4\n%%EOF", "application/pdf")})

    assert response.status_code == 422
    assert "No se pudo extraer texto" in response.json()["detail"]
