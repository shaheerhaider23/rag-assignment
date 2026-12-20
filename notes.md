# Part A answers and decision record

Name: Syed Shaheer Haider
Roll no: TRN-2026-000343
Date: 2026-12-20

## Chunk count

Command:

```text
python -c "import rag; print(len(rag.CHUNKS))"
113
```

The 113-chunk result was produced with `CHUNK_WORDS = 150`, `OVERLAP = 20`, pypdf 7.2.0,
and 47 non-empty processed PDF pages.

## Chunk calculations

The formula is:

```text
n = ceil((L - overlap) / (chunk_size - overlap))
stored words approximately = L + (n - 1) * overlap
```

Case 1: `L = 3000`, `chunk size = 150`, `overlap = 20`

```text
n = ceil((3000 - 20) / (150 - 20))
n = ceil(2980 / 130)
n = ceil(22.923)
n = 23 chunks
stored approximately = 3000 + (23 - 1) * 20
stored approximately = 3000 + 440
stored approximately = 3440 words
overlap overhead = 440 / 3000 = 14.7%
```

Case 2: `L = 3000`, `chunk size = 300`, `overlap = 20`

```text
n = ceil((3000 - 20) / (300 - 20))
n = ceil(2980 / 280)
n = ceil(10.643)
n = 11 chunks
stored approximately = 3000 + (11 - 1) * 20
stored approximately = 3000 + 200
stored approximately = 3200 words
overlap overhead = 200 / 3000 = 6.7%
```

## Parsing defects in day2.pdf page 3

Command used:

```text
python -c "from pypdf import PdfReader; print(PdfReader('data/day2.pdf').pages[2].extract_text()[:700])"
```

1. The PDF uses the symbol `(ANN)`, but the parsed text contains private-use characters:
   `Approximate nearest neighbour ANN`. The rounded brackets are changed and symbols
   intended to mark them are lost.

2. The PDF shows a diagram caption using an em dash, but the parsed output contains
   `Figure 2.3  Two ANN ideas.` and the em dash is replaced by a private-use character.
   The two ANN diagrams and their visual structure are not represented as text.

## Chunk record

Command:

```text
python -c "import rag; print(rag.CHUNKS[10])"
```

Output:

```text
{'chunk_id': 'day1.pdf#p5-c1',
 'text': 'INDEXING · offline · repeated when documents change Load PDF, DOCX, HTML Parse text, tables, OCR Clean headers, footers Chunk size, overlap Attach metadata ...',
 'source': 'day1.pdf',
 'page': 5,
 'access': ['student']}
```

- `chunk_id`: unique identifier for this chunk: the source file, page 5, and chunk 1.
- `text`: the extracted and overlapping word window searched by BM25 and the vector index.
- `source`: the PDF file that contains this chunk.
- `page`: the one-based PDF page number used in a citation.
- `access`: roles allowed to retrieve the chunk; `day1.pdf` is available to students.

## Decision record

| Field | Entry |
|---|---|
| Decision | Use 150 words per chunk with 20 words of overlap. |
| Context | The PDFs are slide decks with short pages, headings, tables, bullets and formulas. |
| Options | 80/20 gives more focused chunks. 300/20 gives fewer, broader chunks. |
| Evidence | At 150/20, hybrid Recall@5 was 1.000 and MRR was 0.929. At 80/20, hybrid MRR fell to 0.907 and BM25 Recall@5 fell to 0.929. |
| Trade-off | 150-word chunks retain more context, but 20-word overlap duplicates some stored words and may combine neighbouring ideas. |
| Revisit if | The corpus changes to full reports or very long sections, or repeated evaluations show that smaller or section-based chunks improve Recall@5 and MRR. |

# Part B results table and three checked questions

## 13 starter questions

```text
{'mode': 'bm25', 'recall@5': 1.0, 'mrr': 0.87, 'abstained_correctly': '3/3'}
{'mode': 'vector', 'recall@5': 1.0, 'mrr': 1.0, 'abstained_correctly': '3/3'}
{'mode': 'hybrid', 'recall@5': 1.0, 'mrr': 0.9, 'abstained_correctly': '3/3'}
```

## Five added questions

The five added questions are q14 to q18:

| ID | Question | Expected pages |
|---|---|---|
| q14 | Exact brute-force multiply-add calculation | day2.pdf p.3 |
| q15 | Why permission filtering is pre-filtering | day2.pdf p.6 and day3.pdf p.4 |
| q16 | Layout-aware Azure parsing service | day4.pdf p.7 and day1.pdf p.8 |
| q17 | Why BM25 penalises long documents | day2.pdf p.3 and day3.pdf p.4 |
| q18 | Default chunk size for Azure integrated vectorization | Unanswerable |

The final `golden.json` contains 18 questions, 14 answerable and 4 unanswerable.

## 18-question evaluation

```text
{'mode': 'bm25', 'recall@5': 1.0, 'mrr': 0.907, 'abstained_correctly': '3/4'}
{'mode': 'vector', 'recall@5': 1.0, 'mrr': 1.0, 'abstained_correctly': '3/4'}
{'mode': 'hybrid', 'recall@5': 1.0, 'mrr': 0.929, 'abstained_correctly': '3/4'}
```

## Controlled change 1: chunk size 150 to 80

Overlap remained 20. This produced 214 chunks.

```text
{'mode': 'bm25', 'recall@5': 0.929, 'mrr': 0.893, 'abstained_correctly': '3/4'}
{'mode': 'vector', 'recall@5': 1.0, 'mrr': 0.911, 'abstained_correctly': '3/4'}
{'mode': 'hybrid', 'recall@5': 1.0, 'mrr': 0.907, 'abstained_correctly': '3/4'}
```

The smaller chunks did not improve the result. I did not keep this change.

## Controlled change 2: LSA dimensions 64 to 32

Chunk size and overlap remained unchanged. This kept 113 chunks.

```text
{'mode': 'bm25', 'recall@5': 1.0, 'mrr': 0.907, 'abstained_correctly': '3/4'}
{'mode': 'vector', 'recall@5': 1.0, 'mrr': 0.964, 'abstained_correctly': '3/4'}
{'mode': 'hybrid', 'recall@5': 1.0, 'mrr': 0.929, 'abstained_correctly': '2/4'}
```

Vector MRR fell and hybrid abstention fell, so this change was not kept.

## Results table

| Change (one at a time) | Recall@5 | MRR | Abstained correctly | Kept? |
|---|---:|---:|---:|---|
| Baseline: BM25 only | 1.000 | 0.907 | 3/4 | Yes, BM25 baseline |
| Hybrid (BM25 + vector, RRF) | 1.000 | 0.929 | 3/4 | Yes |
| Change 1: chunk size 80 | 0.929 BM25 / 1.000 others | 0.893 BM25 / 0.907 hybrid | 3/4 | No |
| Change 2: LSA 32 dimensions | 1.000 | 0.964 vector / 0.929 hybrid | 2/4 hybrid | No |

## Three checked answers

1. Question: "How many multiply-adds does exact brute-force search need per query over one million 768-dimensional chunks?"
   - Output cited `[S1] day2.pdf p.3`.
   - The PDF says 768 million multiply-adds per query.
   - Verdict: correct.

2. Question: "Why is a cross-encoder reranker only used on a shortlist?"
   - Output cited `[S1] day3.pdf p.11`, `[S2] day2.pdf p.6`, and `[S3] day3.pdf p.11`.
   - Page 6 explains that reranking is expensive and precomputation is not possible.
   - Verdict: day2.pdf p.6 supports the answer, although the extract also included an unrelated code-listing page.

3. Question: "A PDF was edited this morning and users still get the old answer. What do I redo?"
   - Output cited `[S1] day1.pdf p.6`.
   - Page 6 says to re-parse, re-chunk, and re-represent the changed document.
   - Verdict: correct.

# Part C pytest output, cache-key explanation and triage row

## Passing test run

```text
.....                                                                    [100%]
5 passed in 2.72s
```

## Deliberately broken permission filter

The filter line was replaced with:

```python
allowed = np.ones(len(CHUNKS), dtype=bool)
```

Actual pytest result:

```text
F.F..                                                                    [100%]
FAILED test_permission.py::test_student_cannot_retrieve_staff_file
FAILED test_permission.py::test_staff_can_read_it
2 failed, 3 passed
```

The unrestricted filter exposed staff-only chunks to the student test and prevented the staff answer
from ranking correctly. The original filter was restored, and the final run was `5 passed`.

## Cache-key explanation

The cache key uses:

```python
norm = " ".join(question.lower().split())
json.dumps([norm, sorted(scope), INDEX_VERSION])
```

If the key contained only the question text, a manager and an intern could ask the same question.
The manager's answer could be cached first, and the intern could receive that cached answer even
though the intern cannot access the manager document. The permission scope prevents this.
The index version prevents old answers being served after documents are re-indexed.
Lowercasing and collapsing whitespace make equivalent questions share a key.

## Triage row

```text
q03 rank 2 | Why is a cross-encoder reranker only used on a shortlist?
q08 rank 2 | How do I calculate the maximum number of chunks that fit in the context window?
```

| Question | In parsed chunks? | In top 5? | Stage | Fix to try |
|---|---|---|---|---|
| Why is a cross-encoder reranker only used on a shortlist? | Yes | Yes, rank 2 | Generation/re-ranking | Re-rank or weight code-listing pages less. If q03 moves to rank 1, MRR should improve. |

# Part D answers

## 1. Precision, recall and reciprocal rank

Top-five marks: `[N, R, R, N, R]`

There are 3 relevant results in 5 positions, and 4 relevant chunks exist overall.

```text
Precision@5 = 3 / 5 = 0.60
Recall@5 = 3 / 4 = 0.75
First relevant result is at rank 2
Reciprocal rank = 1 / 2 = 0.50
```

## 2. Required cache hit rate

```text
h * 0.1 + (1 - h) * 3 = 1.5
0.1h + 3 - 3h = 1.5
3 - 2.9h = 1.5
2.9h = 1.5
h = 1.5 / 2.9
h = 0.5172
```

The required hit rate is approximately 51.72%, or 52%.

## 3. Maximum number of chunks

Available context tokens:

```text
8000 - 600 - 150 - 800 = 6450 tokens
6450 / 400 = 16 remainder 50
```

The largest whole number of chunks is 16.

## 4. Cache-key components

A cache key in a multi-user system should include:

- The sorted permission scope or tenant scope, so one user's restricted answer is never returned to another.
- The index version, so old answers are not served after documents are re-indexed.

The question text should also be normalized, so spacing and capitalisation differences do not create separate entries.

## 5. Cases where RAG is the wrong tool

1. A question requiring an exact calculation over a database, such as "What was total revenue last year?"
   SQL or an analytics query is more reliable than retrieving a few text chunks.

2. A real-time question, such as "How many seats are available now?"
   The source API or live database should be queried instead of a static PDF index.
