# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20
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


def evaluate(mode, k=5):
    recalls = []
    reciprocal_ranks = []
    abstained_ok = 0
    abstained_total = 0
    for record in GOLDEN:
        if not record["pages"]:
            abstained_total += 1
            if rag.answer(record["question"], record["scope"], mode)["abstained"]:
                abstained_ok += 1
            continue
        wanted = {tuple(page) for page in record["pages"]}
        hits = rag.search(record["question"], record["scope"], mode, k)
        found = [(rag.CHUNKS[index]["source"], rag.CHUNKS[index]["page"]) for index in hits]
        recalls.append(len(wanted & set(found)) / len(wanted))
        reciprocal_rank = 0.0
        for rank, page in enumerate(found, start=1):
            if page in wanted:
                reciprocal_rank = 1 / rank
                break
        reciprocal_ranks.append(reciprocal_rank)
    return {
        "mode": mode,
        "recall@5": round(sum(recalls) / len(recalls), 3),
        "mrr": round(sum(reciprocal_ranks) / len(reciprocal_ranks), 3),
        "abstained_correctly": f"{abstained_ok}/{abstained_total}",
    }


def main():
    if not rag.CHUNKS:
        raise SystemExit(
            "Error: real-document index is not built. "
            "Put day1.pdf through day5.pdf in data/ and rerun."
        )
    output_lines = []
    for mode in ["bm25", "vector", "hybrid"]:
        output_lines.append(str(evaluate(mode)))

    for line in output_lines:
        print(line)

    output_folder = PROJECT_ROOT / "outputs"
    output_folder.mkdir(exist_ok=True)
    output_path = output_folder / "evaluation.txt"
    with open(output_path, "w", encoding="utf-8") as output_file:
        for line in output_lines:
            output_file.write(line + "\n")


if __name__ == "__main__":
    main()
