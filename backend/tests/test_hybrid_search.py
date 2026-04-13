from app.retrieval.hybrid_search import rrf_merge


def test_rrf_merge_combines_both_lists() -> None:
    vector_results = [{"doc_id": "doc-a", "page_number": 1, "text": "penalidad por demora", "score": 0.9}]
    bm25_results = [{"doc_id": "doc-b", "page_number": 2, "text": "incumplimiento parcial", "score": 4.0}]

    results = rrf_merge(vector_results, bm25_results)
    doc_ids = {result["doc_id"] for result in results}

    assert doc_ids == {"doc-a", "doc-b"}


def test_rrf_merge_no_duplicates() -> None:
    duplicate = {"doc_id": "doc-a", "page_number": 1, "text": "penalidad por demora", "score": 0.9}

    results = rrf_merge([duplicate], [duplicate])
    doc_ids = [result["doc_id"] for result in results]

    assert len(doc_ids) == len(set(doc_ids))


def test_rrf_score_formula() -> None:
    vector_results = [{"doc_id": "doc-a", "page_number": 1, "text": "penalidad por demora", "score": 0.9}]
    bm25_results = [{"doc_id": "doc-b", "page_number": 2, "text": "incumplimiento parcial", "score": 4.0}]

    results = rrf_merge(vector_results, bm25_results)
    scores = {result["doc_id"]: result["rrf_score"] for result in results}

    assert abs(scores["doc-a"] - (1 / (60 + 1))) < 0.001
    assert abs(scores["doc-b"] - (1 / (60 + 1))) < 0.001
