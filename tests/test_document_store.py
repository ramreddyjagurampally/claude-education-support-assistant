from src.document_store import build_chunks, chunk_text, retrieve


def test_chunk_text_returns_content():
    chunks = chunk_text("A useful sentence. " * 100, chunk_size=200, overlap=40)
    assert len(chunks) > 1
    assert all(chunks)


def test_retrieve_finds_relevant_passage():
    chunks = build_chunks([
        ("faq.md", "Tutoring is available Tuesday and Thursday."),
        ("policy.md", "Printing is limited to ten pages."),
    ])
    result = retrieve("When is tutoring?", chunks, top_k=1)
    assert result
    assert "Tuesday" in result[0].text
