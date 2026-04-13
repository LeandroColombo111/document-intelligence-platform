from pathlib import Path
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.ingestion.indexer import DocumentIndexer, NoExtractableTextError
from app.models import Document

router = APIRouter(tags=["ingestion"])


@router.post("/ingest")
async def ingest_pdf(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos PDF.")
    settings = get_settings()
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / Path(file.filename).name
    content = await file.read()
    file_path.write_bytes(content)
    try:
        return await DocumentIndexer().index(file_path, db)
    except NoExtractableTextError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/ingest/{doc_id}/status")
async def ingest_status(doc_id: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    try:
        document_uuid = UUID(doc_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="doc_id debe ser un UUID válido.") from exc
    document = await db.scalar(select(Document).where(Document.id == document_uuid))
    if document is None:
        raise HTTPException(status_code=404, detail="Documento no encontrado.")
    return {
        "doc_id": str(document.id),
        "filename": document.filename,
        "status": document.status,
        "pages": document.total_pages,
        "chunks": len(document.chunks),
    }


@router.post("/reindex")
async def reindex_changed(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    settings = get_settings()
    results = await DocumentIndexer().reindex_changed(db, settings.upload_dir)
    return {"reindexed": len(results), "documents": results}
