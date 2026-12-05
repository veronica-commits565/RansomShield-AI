from backend.rag.text_splitter import split_text
from backend.rag.retrieval import retrieve_context


def test_text_splitter():
    chunks = split_text("Ransomware is a cybersecurity threat. " * 10, 60, 10)
    assert len(chunks) > 1


def test_knowledge_base_retrieval():
    results = retrieve_context("ransomware suspicious file renaming")
    assert results
    assert "text" in results[0]
