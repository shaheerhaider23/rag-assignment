# Three-Minute Demo

1. Start with the project overview and local, no-API-key architecture.
2. Run `python rag.py "Why is a cross-encoder reranker only used on a shortlist?"`.
3. Open the cited PDF page and verify the answer.
4. Ask `python rag.py "What is the parking fee at the Lahore office?"` to show abstention.
5. Ask the staff-only question in student scope and then staff scope.
6. Run `python scripts/eval.py`.
7. Run `python -m pytest -q`.
