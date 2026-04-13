from app.generation.prompt_builder import PromptBuilder


def test_prompt_includes_page_number(sample_query: str) -> None:
    chunks = [{"text": "Cláusula de penalidades.", "page_number": 5, "doc_name": "contrato.pdf"}]

    prompt = PromptBuilder().build(sample_query, chunks)

    assert "página 5" in prompt


def test_prompt_includes_doc_name(sample_query: str) -> None:
    chunks = [{"text": "Cláusula de penalidades.", "page_number": 5, "doc_name": "contrato.pdf"}]

    prompt = PromptBuilder().build(sample_query, chunks)

    assert "contrato.pdf" in prompt


def test_prompt_includes_query(sample_query: str) -> None:
    chunks = [{"text": "Cláusula de penalidades.", "page_number": 5, "doc_name": "contrato.pdf"}]

    prompt = PromptBuilder().build(sample_query, chunks)

    assert sample_query in prompt
