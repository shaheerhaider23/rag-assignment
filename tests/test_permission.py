# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20
import rag


STAFF_QUESTION = "How many golden questions does the capstone project require?"


def test_student_cannot_retrieve_staff_file(synthetic_index):
    hits = rag.search(STAFF_QUESTION, ["student"])
    assert all(rag.CHUNKS[index]["source"] != "day5.pdf" for index in hits)


def test_student_gets_abstention_for_staff_only_answer(synthetic_index):
    result = rag.answer(STAFF_QUESTION, ["student"])
    assert result["abstained"]


def test_staff_can_read_it(synthetic_index):
    result = rag.answer(STAFF_QUESTION, ["staff"])
    assert not result["abstained"]
    assert any("day5.pdf" in source for source in result["sources"])


def test_cache_key_differs_by_scope(synthetic_index):
    assert rag.cache_key("same question", ["student"]) != rag.cache_key(
        "same question", ["staff"]
    )


def test_cache_key_ignores_spacing_and_case(synthetic_index):
    assert rag.cache_key("Same Question", ["student"]) == rag.cache_key(
        "same question", ["student"]
    )
