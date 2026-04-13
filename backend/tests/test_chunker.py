from app.ingestion.chunker import SemanticChunker


def test_chunk_preserves_page_number() -> None:
    chunker = SemanticChunker()
    nodes = [
        {
            "text": "Esta cláusula describe penalidades por incumplimiento. " * 80,
            "page_number": 5,
            "doc_metadata": {},
        }
    ]

    chunks = chunker.chunk(nodes)

    assert chunks
    assert all(chunk["page_number"] == 5 for chunk in chunks)


def test_chunk_size_within_limits() -> None:
    chunker = SemanticChunker()
    nodes = [
        {
            "text": "El proveedor acepta una penalidad diaria por demora en la entrega. " * 120,
            "page_number": 2,
            "doc_metadata": {},
        }
    ]

    chunks = chunker.chunk(nodes)

    assert all(len(str(chunk["text"]).split()) <= 512 for chunk in chunks)


def test_chunk_returns_nonempty_list() -> None:
    chunker = SemanticChunker()
    nodes = [{"text": "Texto válido de un documento contractual.", "page_number": 1, "doc_metadata": {}}]

    chunks = chunker.chunk(nodes)

    assert len(chunks) > 0
