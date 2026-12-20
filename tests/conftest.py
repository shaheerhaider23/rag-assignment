# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_FOLDER = PROJECT_ROOT / "src"
if str(SRC_FOLDER) not in sys.path:
    sys.path.insert(0, str(SRC_FOLDER))

import rag


@pytest.fixture
def synthetic_index():
    original_chunks = rag.CHUNKS
    original_bm25 = rag.BM25
    original_lsa = rag.LSA
    original_x = rag.X
    original_cache = rag.CACHE.copy()
    original_chunk_words = rag.CHUNK_WORDS
    original_overlap = rag.OVERLAP

    rag.CHUNK_WORDS = 150
    rag.OVERLAP = 20
    chunks = [
        {
            "chunk_id": "day1.pdf#p1-c1",
            "text": "RAG retrieves relevant passages before generating a short answer.",
            "source": "day1.pdf",
            "page": 1,
            "access": ["student"],
        },
        {
            "chunk_id": "day2.pdf#p3-c1",
            "text": "Exact brute force search compares every vector and needs 768 million multiply-adds.",
            "source": "day2.pdf",
            "page": 3,
            "access": ["student"],
        },
        {
            "chunk_id": "day5.pdf#p2-c1",
            "text": "The capstone project requires 18 golden questions.",
            "source": "day5.pdf",
            "page": 2,
            "access": ["staff"],
        },
    ]
    rag.build_index(chunks, dimensions=2)
    yield
    rag.CHUNKS = original_chunks
    rag.BM25 = original_bm25
    rag.LSA = original_lsa
    rag.X = original_x
    rag.CACHE = original_cache
    rag.CHUNK_WORDS = original_chunk_words
    rag.OVERLAP = original_overlap
