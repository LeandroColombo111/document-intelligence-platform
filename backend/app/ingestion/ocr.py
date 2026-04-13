from pathlib import Path
from typing import Any


class OCRUnavailableError(RuntimeError):
    """Raised when local OCR dependencies are missing or fail."""


class PDFOCRExtractor:
    def __init__(self, language: str = "spa+eng", scale: float = 2.0) -> None:
        self.language = language
        self.scale = scale

    def extract(self, file_path: str | Path) -> list[dict[str, Any]]:
        path = Path(file_path)
        try:
            import pypdfium2 as pdfium
            import pytesseract
        except ImportError as exc:
            raise OCRUnavailableError(
                "OCR local no disponible. Instalá pypdfium2, pytesseract y el binario tesseract."
            ) from exc

        document = pdfium.PdfDocument(str(path))
        try:
            nodes: list[dict[str, Any]] = []
            for page_index in range(len(document)):
                page = document[page_index]
                try:
                    bitmap = page.render(scale=self.scale)
                    image = bitmap.to_pil()
                    try:
                        text = self._image_to_text(pytesseract, image)
                    finally:
                        image.close()
                finally:
                    close_page = getattr(page, "close", None)
                    if close_page is not None:
                        close_page()

                nodes.append(
                    {
                        "text": text.strip(),
                        "page_number": page_index + 1,
                        "doc_metadata": {
                            "file_name": path.name,
                            "page_label": str(page_index + 1),
                            "ocr": True,
                        },
                    }
                )
            return nodes
        finally:
            close_document = getattr(document, "close", None)
            if close_document is not None:
                close_document()

    def _image_to_text(self, pytesseract_module: Any, image: Any) -> str:
        try:
            return str(pytesseract_module.image_to_string(image, lang=self.language))
        except pytesseract_module.TesseractError:
            if self.language == "eng":
                raise
            return str(pytesseract_module.image_to_string(image, lang="eng"))
