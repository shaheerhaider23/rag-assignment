# Name: Syed Shaheer Haider   Roll no: TRN-2026-000343   Date: 2026-12-20
"""Mini RAG: parse -> chunk -> index (BM25 + LSA vectors) -> search -> cited
answer or abstain."""
import re
import sys
import glob
import os
import hashlib
import json
import numpy as np
from pypdf import PdfReader
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer


ACCESS = {
    "day1.pdf": ["student"],
    "day2.pdf": ["student"],
    "day3.pdf": ["student"],
    "day4.pdf": ["student"],
    "day5.pdf": ["staff"],
}
CHUNK_WORDS = 150
OVERLAP = 20
ABSTAIN = "The provided documents don't state this."
STOP = set(
    "a an and are as at be by do does for from how in is it of on or "
    "the to what when which who why with you your i my can should".split()
)


def tok(text):
    return re.findall(r"[a-z0-9\-]+", text.lower())


def content(text):
    words = []
    for word in tok(text):
        if word not in STOP:
            words.append(word)
    return words


def load_chunks(folder="data"):
    chunks = []
    for path in sorted(glob.glob(os.path.join(folder, "*.pdf"))):
        name = os.path.basename(path)
        if name not in ACCESS:
            continue
        reader = PdfReader(path)
        for page_number, page in enumerate(reader.pages, start=1):
            words = (page.extract_text() or "").split()
            chunk_number = 0
            step = CHUNK_WORDS - OVERLAP
            last_start = max(len(words) - OVERLAP, 1)
            for start in range(0, last_start, step):
                chunk_number += 1
                text = " ".join(words[start:start + CHUNK_WORDS])
                if len(text) < 40:
                    continue
                chunks.append({
                    "chunk_id": f"{name}#p{page_number}-c{chunk_number}",
                    "text": text,
                    "source": name,
                    "page": page_number,
                    "access": ACCESS[name],
                })
    return chunks


CHUNKS = load_chunks()
BM25 = BM25Okapi([content(chunk["text"]) for chunk in CHUNKS])
LSA = make_pipeline(
    TfidfVectorizer(stop_words="english", sublinear_tf=True),
    TruncatedSVD(64, random_state=0),
    Normalizer(),
)
X = LSA.fit_transform([chunk["text"] for chunk in CHUNKS])


def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, chunk_index in enumerate(ranking, start=1):
            scores[chunk_index] = scores.get(chunk_index, 0) + 1 / (k + rank)
    return sorted(scores, key=lambda chunk_index: -scores[chunk_index])


def search(query, scope, mode="hybrid", k=5):
    """Return the top-k chunks after the permission filter is applied."""
    allowed = np.array([
        bool(set(chunk["access"]) & set(scope))
        for chunk in CHUNKS
    ])
    bm25_scores = BM25.get_scores(content(query))
    bm25_scores[~allowed] = -np.inf
    bm25_rank = [
        index for index in np.argsort(-bm25_scores)[:50]
        if allowed[index]
    ]

    vector_scores = X @ LSA.transform([query])[0]
    vector_scores[~allowed] = -np.inf
    vector_rank = [
        index for index in np.argsort(-vector_scores)[:50]
        if allowed[index]
    ]

    if mode == "bm25":
        ranked = bm25_rank
    elif mode == "vector":
        ranked = vector_rank
    else:
        ranked = rrf([bm25_rank, vector_rank])
    return ranked[:k]


def best_sentence(query, text, size=25):
    """Find the 25-word window with the most question words."""
    question_words = set(content(query))
    words = text.split()
    starts = range(0, max(len(words) - size, 0) + 1, 5)
    best_start = max(
        starts,
        key=lambda start: len(
            question_words & set(content(" ".join(words[start:start + size])))
        ),
    )
    return " ".join(words[best_start:best_start + size])


def answer(query, scope, mode="hybrid", k=3, min_coverage=0.5):
    hits = search(query, scope, mode, k)
    question_words = set(content(query))
    if hits:
        chunk_words = set(content(CHUNKS[hits[0]]["text"]))
        coverage = len(question_words & chunk_words) / max(len(question_words), 1)
    else:
        coverage = 0

    if coverage < min_coverage:
        return {
            "answer": ABSTAIN,
            "abstained": True,
            "sources": [],
        }

    lines = []
    sources = []
    for number, chunk_index in enumerate(hits, start=1):
        chunk = CHUNKS[chunk_index]
        lines.append(f"{best_sentence(query, chunk['text'])} [S{number}]")
        sources.append(f"[S{number}] {chunk['source']} p.{chunk['page']}")
    return {
        "answer": " ".join(lines),
        "abstained": False,
        "sources": sources,
    }


INDEX_VERSION = "2026-12-20"


def cache_key(question, scope):
    norm = " ".join(question.lower().split())
    payload = json.dumps([norm, sorted(scope), INDEX_VERSION])
    return hashlib.sha256(payload.encode()).hexdigest()


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is the formula for Reciprocal Rank Fusion?"
    result = answer(question, ["student"])
    print(result["answer"])
    print(*result["sources"], sep="\n")
