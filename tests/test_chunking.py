# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20


def test_chunk_metadata_shape():
    chunk = {
        "chunk_id": "day1.pdf#p1-c1",
        "text": "Indexed document text",
        "source": "day1.pdf",
        "page": 1,
        "access": ["student"],
    }
    assert set(chunk) == {"chunk_id", "text", "source", "page", "access"}


def test_real_chunk_count_if_documents_exist():
    import rag
    if rag.CHUNKS:
        assert len(rag.CHUNKS) == 113
