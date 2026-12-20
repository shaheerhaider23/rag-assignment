# Final Project Verification and GitHub Readiness Audit

Name: Syed Shaheer Haider
Roll no: TRN-2026-000343
Date: 2026-12-20

## A. Project structure

Status of required files and directories:

| Path | Status |
|---|---|
| `src/rag.py` | Present |
| `scripts/eval.py` | Present |
| `scripts/triage.py` | Present |
| `tests/test_permission.py` | Present |
| `tests/test_chunking.py` | Present |
| `tests/test_retrieval.py` | Present |
| `tests/test_cache.py` | Present |
| `tests/test_real_documents.py` | Present |
| `data/` | Present with five PDFs locally |
| `outputs/` | Present |
| `docs/architecture.md` | Present |
| `docs/pipeline.md` | Present |
| `docs/experiments.md` | Present |
| `docs/demo_guide.md` | Present |
| `.github/workflows/ci.yml` | Present |
| `.github/workflows/evaluation.yml` | Present |
| `golden.json` | Present |
| `notes.md` | Present |
| `README.md` | Present |
| `requirements.txt` | Present |
| `.gitignore` | Present |
| `LICENSE` | Present |

Root compatibility entry points `rag.py`, `eval.py`, `triage.py`, and
`test_permission.py` are also present.

## B. Code verification

- Python compilation completed successfully.
- No syntax errors were found.
- The core implementation is in `src/rag.py`.
- Root entry-point wrappers use `src/rag.py` or `scripts/`.
- Permission filtering is applied before ranking.
- Retrieval mode validation rejects unknown modes.
- Empty scopes return no results.
- Small corpora use a valid, automatically limited SVD component count.
- Cache runtime keys include scope and retrieval mode.
- `test_permission.py` in the root is a compatibility submission file; actual
  pytest checks are in `tests/test_permission.py`.

## C. Document processing

Actual PDF measurements:

- Five PDFs found: `day1.pdf` through `day5.pdf`
- PDF pages: 47
- Pages containing text: 47
- Empty pages: 0
- Original configuration chunks: 113
- PDF chunk count for 80 words: 214, measured from the page-bounded chunk
  calculation
- Page numbering is one-based.

## D. Retrieval verification

Baseline 18-question evaluation:

| Mode | Recall@5 | MRR | Abstained correctly |
|---|---:|---:|---:|
| BM25 | 1.000 | 0.907 | 3/4 |
| Vector/LSA | 1.000 | 1.000 | 3/4 |
| Hybrid RRF | 1.000 | 0.929 | 3/4 |

RRF combines ranking positions, not raw BM25 scores or cosine scores.

Experiment 1:

- Chunk size 150 -> 80
- Overlap remained 20
- Measured chunk count: 214
- BM25 Recall@5: 0.929
- BM25 MRR: 0.893
- Vector Recall@5: 1.000
- Vector MRR: 0.911
- Hybrid Recall@5: 1.000
- Hybrid MRR: 0.907
- Abstention: 3/4

Experiment 2:

- LSA dimensions 64 -> 32
- Chunk size and overlap unchanged
- BM25 unchanged
- Vector MRR fell from 1.000 to 0.964
- Hybrid MRR remained 0.929
- Hybrid abstention fell from 3/4 to 2/4

Both negative or weaker experiments remain documented and the original
configuration is restored.

## E. Security verification

- Separate permission suite: 5 passed.
- Student requests cannot retrieve `day5.pdf`.
- Staff requests can retrieve `day5.pdf`.
- Empty scopes return no retrieval results.
- Permission filtering is applied before ranking.
- Cache keys differ for student and staff scopes.
- Normalized equivalent questions create identical keys.
- Runtime cache keys include retrieval mode.

## F. Evaluation

- `golden.json` contains exactly 18 records.
- Every ID is unique.
- Answerable questions: 14.
- Unanswerable questions: 4.
- Required fields are present.
- `scripts/eval.py` ran successfully and saved output to
  `outputs/evaluation.txt`.

## G. Automated tests

Final result:

```text
17 passed in 0.07s
```

The suite is primarily synthetic and does not require private PDFs.
Real-document tests skip cleanly if the private PDFs are unavailable.
The permission suite passed separately:

```text
5 passed
```

The rebuilt, extracted PDF-free submission archive ran its tests with 15 passed
and 2 real-document tests skipped, as expected without PDFs in the archive.

## H. GitHub Actions

- `ci.yml` has valid push, pull-request, and manual triggers.
- CI installs pinned dependencies and runs compilation and pytest.
- No private PDFs are required for ordinary CI.
- `evaluation.yml` supports manual runs.
- Evaluation is skipped clearly when the five PDFs are absent.
- Evaluation output is uploaded as an artifact.
- Workflow syntax was reviewed; YAML validity should be confirmed by GitHub's
  hosted runner when triggered.

## I. Documentation

- README installation and run commands match the restored structure.
- Architecture, pipeline, experiments, and demo documents are present.
- `notes.md` contains the assignment Parts A-D and real measured values.
- No broken external links or API instructions are present.

## J. Privacy

- `data/*.pdf` is ignored.
- `.env`, virtual environments, Python caches, ZIP files, and output text files
  are ignored.
- No credentials or private keys were found in project text.
- The private PDFs remain local and must not be committed.
- The existing submission ZIP was reviewed to contain assignment source files,
  not PDFs.

## K. Remaining work

- The corrected ZIP is local and has not been pushed.
- GitHub Actions hosted runs have not yet been triggered or verified.
- The TA must provide the private PDFs or the user must place them in `data/`
  to run full document evaluation after extraction.

## L. Final decision

READY AFTER MINOR FIXES
