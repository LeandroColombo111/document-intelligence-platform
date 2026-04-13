from app.ingestion.ocr import PDFOCRExtractor
from app.ingestion.parser import PDFParser


class FakeDocument:
    def __init__(self, text: str, page_number: int) -> None:
        self.text = text
        self.metadata = {"page_number": page_number}


class FakeReaderWithEmptyPage:
    def __init__(self, input_files: list[str]) -> None:
        self.input_files = input_files

    def load_data(self) -> list[FakeDocument]:
        return [FakeDocument("", 1)]


class FakeReaderWithTextLayer:
    def __init__(self, input_files: list[str]) -> None:
        self.input_files = input_files

    def load_data(self) -> list[FakeDocument]:
        return [FakeDocument("Texto extraible sin OCR.", 1)]


class FakeOCRExtractor(PDFOCRExtractor):
    def __init__(self) -> None:
        super().__init__()
        self.called = False

    def extract(self, file_path: object) -> list[dict[str, object]]:
        self.called = True
        return [{"text": "Texto extraido por OCR.", "page_number": 1, "doc_metadata": {"ocr": True}}]


def test_parser_uses_ocr_when_page_has_no_text(monkeypatch) -> None:
    monkeypatch.setattr("app.ingestion.parser.SimpleDirectoryReader", FakeReaderWithEmptyPage)
    ocr_extractor = FakeOCRExtractor()

    nodes = PDFParser(ocr_extractor=ocr_extractor).parse("scan.pdf")

    assert ocr_extractor.called is True
    assert nodes[0]["text"] == "Texto extraido por OCR."
    assert nodes[0]["page_number"] == 1


def test_parser_skips_ocr_when_text_layer_exists(monkeypatch) -> None:
    monkeypatch.setattr("app.ingestion.parser.SimpleDirectoryReader", FakeReaderWithTextLayer)
    ocr_extractor = FakeOCRExtractor()

    nodes = PDFParser(ocr_extractor=ocr_extractor).parse("text.pdf")

    assert ocr_extractor.called is False
    assert nodes[0]["text"] == "Texto extraible sin OCR."
