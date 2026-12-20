# Name: Syed Shaheer Haider   Roll no: TRN-2026-000343   Date: 2026-12-20
import json
import rag


GOLDEN = json.load(open("golden.json", encoding="utf-8"))

for record in GOLDEN:
    if not record["pages"]:
        continue
    wanted_pages = {tuple(page) for page in record["pages"]}
    hits = rag.search(record["question"], record["scope"], "hybrid", 5)
    found_pages = [
        (rag.CHUNKS[index]["source"], rag.CHUNKS[index]["page"])
        for index in hits
    ]
    rank = None
    for current_rank, page in enumerate(found_pages, start=1):
        if page in wanted_pages:
            rank = current_rank
            break
    rank_text = rank if rank is not None else "NOT in top 5"
    print(record["id"], "rank", rank_text, "|", record["question"][:60])
