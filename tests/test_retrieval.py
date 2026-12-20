# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20
import rag


def test_reciprocal_rank_fusion():
    rankings = [[0, 1, 2], [1, 0, 2]]
    fused = rag.rrf(rankings)
    assert fused[0] in (0, 1)


def test_empty_scope_grants_no_access(synthetic_index):
    assert rag.search("RAG", [], "bm25", 5) == []
    assert rag.search("RAG", [], "vector", 5) == []
    assert rag.search("RAG", [], "hybrid", 5) == []


def test_every_mode_respects_permissions(synthetic_index):
    for mode in ("bm25", "vector", "hybrid"):
        hits = rag.search("golden questions", ["student"], mode, 50)
        assert all(rag.CHUNKS[index]["source"] != "day5.pdf" for index in hits)


def test_invalid_mode_is_rejected(synthetic_index):
    try:
        rag.search("RAG", ["student"], "unknown")
        assert False
    except ValueError:
        assert True
