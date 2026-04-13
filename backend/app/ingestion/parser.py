from pathlib import Path
from typing import Any

from llama_index.core import SimpleDirectoryReader

from app.ingestion.ocr import PDFOCRExtractor


class PDFParser:
    def __init__(self, ocr_extractor: PDFOCRExtractor | None = None) -> None:
        self.ocr_extractor = ocr_extractor or PDFOCRExtractor()

    def parse(self, file_path: str | Path) -> list[dict[str, Any]]:
        path = Path(file_path)
        documents = SimpleDirectoryReader(input_files=[str(path)]).load_data()
        parsed_nodes: list[dict[str, Any]] = []
        for index, document in enumerate(documents, start=1):
            metadata = dict(document.metadata or {})
            page_number = self._extract_page_number(metadata, index)
            parsed_nodes.append(
                {
                    "text": document.text or "",
                    "page_number": page_number,
                    "doc_metadata": metadata,
                }
            )
        if not parsed_nodes or any(not node["text"].strip() for node in parsed_nodes):
            parsed_nodes = self._fill_empty_pages_with_ocr(path, parsed_nodes)
        return parsed_nodes

    def _fill_empty_pages_with_ocr(self, path: Path, parsed_nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        ocr_nodes = self.ocr_extractor.extract(path)
        if not parsed_nodes:
            return ocr_nodes

        ocr_by_page = {node["page_number"]: node for node in ocr_nodes}
        merged_nodes: list[dict[str, Any]] = []
        for node in parsed_nodes:
            if node["text"].strip():
                merged_nodes.append(node)
                continue
            ocr_node = ocr_by_page.get(node["page_number"])
            merged_nodes.append(ocr_node or node)
        return merged_nodes

    @staticmethod
    def _extract_page_number(metadata: dict[str, Any], fallback: int) -> int:
        for key in ("page_number", "page_label", "page"):
            value = metadata.get(key)
            if value is None:
                continue
            try:
                return int(value)
            except (TypeError, ValueError):
                continue
        return fallback
