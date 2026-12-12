"""Measure retrieval quality and refusals against a question set."""

from __future__ import annotations

from pathlib import Path

import yaml

from .answer import answer
from .retrieve import Retriever


def evaluate(retriever: Retriever, questions_path: str | Path, k: int = 3) -> dict:
    questions = yaml.safe_load(Path(questions_path).read_text())
    rows, hit1, hitk, rr, refusals_ok, answerable, unanswerable = [], 0, 0, 0.0, 0, 0, 0
    for q in questions:
        hits = retriever.search(q["question"], k)
        docs = [h.passage.doc for h in hits]
        if q["expect"] == "none":
            unanswerable += 1
            ok = not answer(q["question"], retriever, k, use_llm=False).found
            refusals_ok += ok
            rows.append({"question": q["question"], "expect": "none", "ok": ok, "got": docs[:1]})
            continue
        answerable += 1
        rank = docs.index(q["expect"]) + 1 if q["expect"] in docs else None
        hit1 += rank == 1
        hitk += rank is not None
        rr += 1 / rank if rank else 0
        rows.append({"question": q["question"], "expect": q["expect"], "rank": rank, "got": docs[:1]})
    return {
        "hit@1": round(hit1 / answerable, 3),
        f"hit@{k}": round(hitk / answerable, 3),
        "mrr": round(rr / answerable, 3),
        "refusal_accuracy": round(refusals_ok / unanswerable, 3) if unanswerable else None,
        "answerable": answerable,
        "unanswerable": unanswerable,
        "rows": rows,
    }
