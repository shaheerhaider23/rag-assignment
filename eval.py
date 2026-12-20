# Name: Syed Shaheer Haider      Roll no: TRN-2026-000343   Date: 2026-12-20
import json
import rag


GOLDEN = json.load(open("golden.json", encoding="utf-8"))


def evaluate(mode, k=5):
    recalls = []
    reciprocal_ranks = []
    abstained_ok = 0
    abstained_total = 0

    for record in GOLDEN:
        if not record["pages"]:
            abstained_total += 1
            result = rag.answer(record["question"], record["scope"], mode)
            if result["abstained"]:
                abstained_ok += 1
            continue

        wanted_pages = {tuple(page) for page in record["pages"]}
        hits = rag.search(record["question"], record["scope"], mode, k)
        found_pages = [
            (rag.CHUNKS[index]["source"], rag.CHUNKS[index]["page"])
            for index in hits
        ]

        recalls.append(len(wanted_pages & set(found_pages)) / len(wanted_pages))

        reciprocal_rank = 0.0
        for rank, page in enumerate(found_pages, start=1):
            if page in wanted_pages:
                reciprocal_rank = 1 / rank
                break
        reciprocal_ranks.append(reciprocal_rank)

    return {
        "mode": mode,
        "recall@5": round(sum(recalls) / len(recalls), 3),
        "mrr": round(sum(reciprocal_ranks) / len(reciprocal_ranks), 3),
        "abstained_correctly": f"{abstained_ok}/{abstained_total}",
    }


if __name__ == "__main__":
    for mode in ["bm25", "vector", "hybrid"]:
        print(evaluate(mode))
