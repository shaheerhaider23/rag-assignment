# Name: Syed Shaheer Haider   Roll no: TRN-2026-000343   Date: 2026-12-20
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_FOLDER = PROJECT_ROOT / "src"
if str(SRC_FOLDER) not in sys.path:
    sys.path.insert(0, str(SRC_FOLDER))

import rag


GOLDEN_PATH = PROJECT_ROOT / "golden.json"
GOLDEN = json.load(open(GOLDEN_PATH, encoding="utf-8"))


def main():
    if not rag.CHUNKS:
        raise SystemExit(
            "Error: real-document index is not built. "
            "Put day1.pdf through day5.pdf in data/ and rerun."
        )
    for record in GOLDEN:
        if not record["pages"]:
            continue
        wanted = {tuple(page) for page in record["pages"]}
        hits = rag.search(record["question"], record["scope"], "hybrid", 5)
        found = [(rag.CHUNKS[index]["source"], rag.CHUNKS[index]["page"]) for index in hits]
        rank = None
        for current_rank, page in enumerate(found, start=1):
            if page in wanted:
                rank = current_rank
                break
        rank_text = rank if rank is not None else "NOT in top 5"
        print(record["id"], "rank", rank_text, "|", record["question"][:60])


if __name__ == "__main__":
    main()
