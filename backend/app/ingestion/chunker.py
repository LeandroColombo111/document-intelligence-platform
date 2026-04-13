from typing import Any

from llama_index.core.node_parser import SentenceSplitter


class SemanticChunker:
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50) -> None:
        self.splitter = SentenceSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    def chunk(self, nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        chunks: list[dict[str, Any]] = []
        chunk_index = 0
        for node in nodes:
            text = node.get("text", "")
            if not text.strip():
                continue
            for chunk_text in self.splitter.split_text(text):
                chunks.append(
                    {
                        "text": chunk_text,
                        "page_number": int(node.get("page_number") or 1),
                        "chunk_index": chunk_index,
                    }
                )
                chunk_index += 1
        return chunks
