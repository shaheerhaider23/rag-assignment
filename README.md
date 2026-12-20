# Document-Grounded RAG Assistant

Name: Syed Shaheer Haider
Roll no: TRN-2026-000343
Date: 2026-12-20

This project is a local document-grounded RAG assistant for five Week 6 PDF
slide decks. It uses BM25, TF-IDF/LSA, Reciprocal Rank Fusion, permission
filtering, extractive answers, citations, and abstention. It does not use an
external LLM or API key.

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy the five supplied PDFs into `data/` using exactly these names:

```text
data/day1.pdf
data/day2.pdf
data/day3.pdf
data/day4.pdf
data/day5.pdf
```

The PDFs are excluded from Git.

## Run

```bash
python rag.py "Why is a cross-encoder reranker only used on a shortlist?"
python rag.py --scope student --mode hybrid "What is Reciprocal Rank Fusion?"
python rag.py --scope staff --mode hybrid "How many golden questions does the capstone require?"
python scripts/eval.py
python scripts/triage.py
python -m pytest -q
```

Root compatibility entry points `rag.py`, `eval.py`, and `triage.py` also work.

## Structure

```text
src/rag.py                 Core RAG implementation
scripts/eval.py            Retrieval evaluation
scripts/triage.py          Failure triage
tests/                     pytest test suite
golden.json                18 evaluation questions
notes.md                   Assignment report
data/                      Private PDFs, not committed
docs/                      Architecture and assignment documentation
.github/workflows/         CI and evaluation workflows
```

## Retrieval and security

The default chunk size is 150 words with 20-word overlap. BM25 provides
keyword retrieval, TF-IDF plus TruncatedSVD and Normalizer provides LSA vector
retrieval, and Reciprocal Rank Fusion combines ranks with `k = 60`.

`day5.pdf` is restricted to the `staff` scope. Permission filtering occurs before
ranking in every mode. The exact abstention message is:

```text
The provided documents don't state this.
```

Cache keys are SHA-256 hashes of normalized question text, sorted scope, and
index version. The runtime cache key also separates retrieval modes.
