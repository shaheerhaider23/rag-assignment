# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20
import rag


def test_normalized_key(synthetic_index):
    first = rag.cache_key("  Same   Question ", ["student"])
    second = rag.cache_key("same question", ["student"])
    assert first == second


def test_scope_key(synthetic_index):
    assert rag.cache_key("same", ["student"]) != rag.cache_key("same", ["staff"])


def test_cache_hit_and_miss(synthetic_index):
    rag.CACHE.clear()
    first, hit = rag.cached_answer("RAG retrieves passages", ["student"], "hybrid")
    second, hit_again = rag.cached_answer("RAG retrieves passages", ["student"], "hybrid")
    assert hit is False
    assert hit_again is True
    assert first == second


def test_mode_is_part_of_runtime_cache_key(synthetic_index):
    rag.CACHE.clear()
    rag.cached_answer("RAG", ["student"], "bm25")
    rag.cached_answer("RAG", ["student"], "vector")
    assert len(rag.CACHE) == 2
