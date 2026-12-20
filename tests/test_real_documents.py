# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20
import pytest
import rag


pytestmark = pytest.mark.skipif(
    not rag.CHUNKS,
    reason="Private lecture PDFs are not available.",
)


def test_real_index_has_113_chunks():
    assert len(rag.CHUNKS) == 113


def test_real_student_cannot_retrieve_staff_file():
    hits = rag.search("How many golden questions does the capstone project require?", ["student"])
    assert all(rag.CHUNKS[index]["source"] != "day5.pdf" for index in hits)
