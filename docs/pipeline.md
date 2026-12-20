# Pipeline

- `clean_text(text)`: normalizes whitespace while preserving technical text.
- `load_chunks(folder)`: loads exactly the five configured PDF names and creates
  page-bounded chunks.
- `build_index(chunk_list, dimensions)`: builds BM25 and LSA indexes and adjusts
  SVD dimensions for small corpora.
- `rrf(rankings, k)`: combines rankings using reciprocal rank scores.
- `search(query, scope, mode, k)`: filters permissions, ranks results, and fuses
  ranks for hybrid retrieval.
- `best_sentence(query, text, size)`: chooses the 25-word window with the most
  question words.
- `answer(query, scope, mode, k, min_coverage)`: returns an extractive answer or
  exact abstention.
- `cache_key(question, scope)`: creates a deterministic SHA-256 key.
- `cached_answer(question, scope, mode)`: performs an in-memory cache lookup and
  separates retrieval modes.
