# Name: Syed Shaheer Haider   Roll no: TRN-2026-000343   Date: 2026-12-20
"""Mini RAG: parse -> chunk -> index (BM25 + LSA vectors) -> search -> cited
answer or abstain."""
import re
import sys
import glob
import os
import hashlib
import json
import argparse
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


def clean_text(text):
    """Collapse whitespace without removing technical punctuation or numbers."""
    if text is None:
        return ""
    return " ".join(text.split())


def load_chunks(folder="data", chunk_words=None, overlap=None):
    if chunk_words is None:
        chunk_words = CHUNK_WORDS
    if overlap is None:
        overlap = OVERLAP
    if overlap >= chunk_words:
        raise ValueError("Overlap must be smaller than chunk size.")

    missing = []
    for name in ACCESS:
        if not os.path.exists(os.path.join(folder, name)):
            missing.append(name)
    if missing:
        raise FileNotFoundError(
            "Missing PDF(s): " + ", ".join(missing)
            + ". Put day1.pdf through day5.pdf in data/."
        )

    chunks = []
    for path in sorted(glob.glob(os.path.join(folder, "*.pdf"))):
        name = os.path.basename(path)
        if name not in ACCESS:
            continue
        reader = PdfReader(path)
        for page_number, page in enumerate(reader.pages, start=1):
            words = clean_text(page.extract_text()).split()
            chunk_number = 0
            step = chunk_words - overlap
            last_start = max(len(words) - overlap, 1)
            for start in range(0, last_start, step):
                chunk_number += 1
                text = " ".join(words[start:start + chunk_words])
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


CHUNKS = []
BM25 = None
LSA = None
X = None
CACHE = {}


def build_index(chunk_list=None, dimensions=64):
    global CHUNKS, BM25, LSA, X
    if chunk_list is None:
        chunk_list = load_chunks()
    if not chunk_list:
        raise ValueError("Cannot build an index from zero chunks")

    CHUNKS = chunk_list
    BM25 = BM25Okapi([content(chunk["text"]) for chunk in CHUNKS])

    tfidf = TfidfVectorizer(stop_words="english", sublinear_tf=True)
    tfidf_matrix = tfidf.fit_transform([chunk["text"] for chunk in CHUNKS])
    limit = min(tfidf_matrix.shape[0], tfidf_matrix.shape[1]) - 1
    dimensions = max(1, min(dimensions, limit))
    svd = TruncatedSVD(dimensions, random_state=0)
    normalizer = Normalizer()
    X = normalizer.fit_transform(svd.fit_transform(tfidf_matrix))
    LSA = {
        "tfidf": tfidf,
        "svd": svd,
        "normalizer": normalizer,
    }
    CACHE.clear()


try:
    build_index()
except FileNotFoundError:
    CHUNKS = []
    BM25 = None
    LSA = None
    X = None


def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, chunk_index in enumerate(ranking, start=1):
            scores[chunk_index] = scores.get(chunk_index, 0) + 1 / (k + rank)
    return sorted(scores, key=lambda chunk_index: -scores[chunk_index])


def search(query, scope, mode="hybrid", k=5):
    """Return the top-k chunks after the permission filter is applied."""
    if BM25 is None or LSA is None or X is None:
        raise RuntimeError(
            "Index is not built. Put day1.pdf through day5.pdf in data/."
        )
    if mode not in ("bm25", "vector", "hybrid"):
        raise ValueError("Mode must be bm25, vector or hybrid.")
    if not scope:
        return []
    if not " ".join(tok(query)):
        return []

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

    vector_query = LSA["tfidf"].transform([query])
    vector_query = LSA["svd"].transform(vector_query)
    vector_query = LSA["normalizer"].transform(vector_query)[0]
    vector_scores = X @ vector_query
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


def cached_answer(question, scope, mode="hybrid"):
    key = cache_key(question, scope) + ":" + mode
    if key in CACHE:
        return CACHE[key], True
    result = answer(question, scope, mode)
    CACHE[key] = result
    return result, False


def main():
    parser = argparse.ArgumentParser(description="Ask the Week 6 slides a question.")
    parser.add_argument("question", nargs="*")
    parser.add_argument("--scope", choices=["student", "staff"], default="student")
    parser.add_argument("--mode", choices=["bm25", "vector", "hybrid"], default="hybrid")
    args = parser.parse_args()
    question = " ".join(args.question) or "What is the formula for Reciprocal Rank Fusion?"

    try:
        result, cache_hit = cached_answer(question, [args.scope], args.mode)
    except (RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(result["answer"])
    for source in result["sources"]:
        print(source)
    return 0


if __name__ == "__main__":
    sys.exit(main())
