import hashlib
import uuid
from datetime import date
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.ingestion.chunker import SemanticChunker
from app.ingestion.embedder import OllamaEmbedder
from app.ingestion.metadata_extractor import MetadataExtractor
from app.ingestion.parser import PDFParser
from app.models import Chunk, Document


class NoExtractableTextError(ValueError):
    """Raised when a PDF has pages but no text layer to index."""


class DocumentIndexer:
    def __init__(self) -> None:
        self.parser = PDFParser()
        self.chunker = SemanticChunker()
        self.metadata_extractor = MetadataExtractor()
        self.embedder = OllamaEmbedder()

    async def index(self, file_path: str | Path, db: AsyncSession) -> dict[str, Any]:
        path = Path(file_path)
        file_hash = self._md5(path)
        existing = await db.scalar(select(Document).where(Document.filename == path.name))
        if existing and existing.file_hash == file_hash and existing.status == "ready" and existing.chunks:
            return {
                "doc_id": str(existing.id),
                "status": existing.status,
                "chunks": len(existing.chunks),
                "pages": existing.total_pages,
                "skipped": True,
            }

        document = existing or Document(filename=path.name, file_hash=file_hash, status="processing")
        document.file_hash = file_hash
        document.status = "processing"
        db.add(document)
        await db.flush()

        try:
            await db.execute(delete(Chunk).where(Chunk.doc_id == document.id))
            await self._delete_qdrant_points_for_doc(str(document.id))

            parsed_nodes = self.parser.parse(path)
            document.total_pages = max((node["page_number"] for node in parsed_nodes), default=0)
            if not any((node.get("text") or "").strip() for node in parsed_nodes):
                raise NoExtractableTextError(
                    "No se pudo extraer texto del PDF. Es probable que sea un PDF escaneado o compuesto por imágenes; "
                    "este pipeline necesita PDFs con capa de texto."
                )

            chunks = self.chunker.chunk(parsed_nodes)
            if not chunks:
                raise NoExtractableTextError(
                    "No se generaron chunks para indexar. Revisá que el PDF tenga texto seleccionable."
                )

            sample = "\n\n".join(node["text"] for node in parsed_nodes[:3])
            metadata = await self.metadata_extractor.extract(sample)

            document.doc_type = metadata["doc_type"]
            document.author = metadata["author"]
            document.doc_date = date.fromisoformat(metadata["doc_date"]) if metadata.get("doc_date") else None
            document.status = "processing"
            await db.flush()

            embeddings = await self.embedder.embed([chunk["text"] for chunk in chunks])
            await self._ensure_collection(len(embeddings[0]) if embeddings else 768)

            chunk_rows: list[Chunk] = []
            points = []
            for chunk, vector in zip(chunks, embeddings, strict=True):
                qdrant_id = str(uuid.uuid4())
                chunk_row = Chunk(
                    doc_id=document.id,
                    text=chunk["text"],
                    page_number=chunk["page_number"],
                    chunk_index=chunk["chunk_index"],
                    qdrant_id=qdrant_id,
                )
                chunk_rows.append(chunk_row)
                points.append(
                    {
                        "id": qdrant_id,
                        "vector": vector,
                        "payload": {
                            "text": chunk["text"],
                            "page_number": chunk["page_number"],
                            "doc_name": path.name,
                            "doc_id": str(document.id),
                            "chunk_index": chunk["chunk_index"],
                        },
                    }
                )
            if points:
                await self._upsert_points(points)
            db.add_all(chunk_rows)
            document.status = "ready"
            await db.commit()
            await self._rebuild_bm25(db)
            return {
                "doc_id": str(document.id),
                "status": document.status,
                "chunks": len(chunk_rows),
                "pages": document.total_pages,
                "metadata": metadata,
            }
        except Exception:
            document.status = "error"
            await db.commit()
            raise

    async def reindex_changed(self, db: AsyncSession, upload_dir: str | Path) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        rows = (await db.execute(select(Document))).scalars().all()
        for document in rows:
            path = Path(upload_dir) / document.filename
            if path.exists() and self._md5(path) != document.file_hash:
                results.append(await self.index(path, db))
        return results

    @staticmethod
    def _md5(path: Path) -> str:
        digest = hashlib.md5()
        with path.open("rb") as file:
            for block in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    async def _ensure_collection(self, vector_size: int) -> None:
        settings = get_settings()
        async with httpx.AsyncClient(timeout=30.0) as client:
            exists = await client.get(f"{settings.qdrant_url}/collections/{settings.qdrant_collection}")
            if exists.status_code == 200:
                return
            response = await client.put(
                f"{settings.qdrant_url}/collections/{settings.qdrant_collection}",
                json={"vectors": {"size": vector_size, "distance": "Cosine"}},
            )
            response.raise_for_status()

    async def _upsert_points(self, points: list[dict[str, Any]]) -> None:
        settings = get_settings()
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.put(
                f"{settings.qdrant_url}/collections/{settings.qdrant_collection}/points?wait=true",
                json={"points": points},
            )
            response.raise_for_status()

    async def _delete_qdrant_points_for_doc(self, doc_id: str) -> None:
        settings = get_settings()
        async with httpx.AsyncClient(timeout=30.0) as client:
            await client.post(
                f"{settings.qdrant_url}/collections/{settings.qdrant_collection}/points/delete?wait=true",
                json={"filter": {"must": [{"key": "doc_id", "match": {"value": doc_id}}]}},
            )

    async def _rebuild_bm25(self, db: AsyncSession) -> None:
        from app.retrieval.bm25_search import BM25Search

        result = await db.execute(select(Chunk, Document).join(Document, Chunk.doc_id == Document.id))
        chunks = [
            {
                "text": chunk.text,
                "page_number": chunk.page_number,
                "doc_name": document.filename,
                "doc_id": str(document.id),
                "score": 0.0,
            }
            for chunk, document in result.all()
        ]
        BM25Search().build_index(chunks)
