"""Keyword retrieval (BM25) over passages, with a title boost and a "not found" threshold.

BM25 needs no model download or API key, is fast, and explains itself: a
passage ranks highly because it shares rare words with the question. See
docs/adr/0001 for why this is the default.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from rank_bm25 import BM25Okapi

from .corpus import Passage

_STOP = set(
    "a an and are as at be by did do does for from had has have how i in is it its of on or our should that the "
    "their them there this to was we were what when where which who why will with you".split()
)


def stem(word: str) -> str:
    """A small, predictable stemmer: compare/compared/comparing and warehouse/warehouses match."""
    w = word
    if len(w) > 5 and w.endswith("ing"):
        w = w[:-3]
    elif len(w) > 4 and w.endswith("ied"):
        w = w[:-3] + "y"
    elif len(w) > 4 and w.endswith("ed"):
        w = w[:-2]
    elif len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    if len(w) > 4 and w.endswith("e"):
        w = w[:-1]
    return w


def tokens(text: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in _STOP and len(w) > 1]


_INTENT_SECTIONS = {
    "why": {"reasons", "context"},
    "what do": {"steps", "decision"},
    "how do": {"steps", "decision"},
    "what happen": {"consequences"},
    "what if": {"consequences", "likely causes"},
}


def preferred_sections(question: str) -> set[str]:
    q = f" {question.lower().strip()}"
    found: set[str] = set()
    for cue, sections in _INTENT_SECTIONS.items():
        if f" {cue}" in q:
            found |= sections
    return found


@dataclass(frozen=True)
class Hit:
    passage: Passage
    score: float


class Retriever:
    def __init__(self, passages: list[Passage], min_score: float = 2.0, min_coverage: float = 0.4):
        self.passages = passages
        self.min_score = min_score
        self.min_coverage = min_coverage
        self._docs = [tokens(f"{p.title} {p.title} {p.section} {p.text}") for p in passages]
        self._doc_terms = [set(d) for d in self._docs]
        self.bm25 = BM25Okapi(self._docs)

    def search(self, query: str, k: int = 4) -> list[Hit]:
        q = tokens(query)
        if not q:
            return []
        scores = list(self.bm25.get_scores(q))
        preferred = preferred_sections(query)
        for i, p in enumerate(self.passages):
            # Favour the section that answers this kind of question, e.g. Reasons for "why".
            if scores[i] > 0 and p.section.lower() in preferred:
                scores[i] *= 1.6
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        hits = [Hit(self.passages[i], float(scores[i])) for i in ranked[:k] if scores[i] > 0]
        if not hits or hits[0].score < self.min_score:
            return []
        # Refuse when the best passage shares only a stray word with the question.
        terms = set(q)
        coverage = len(terms & self._doc_terms[ranked[0]]) / len(terms)
        if coverage < self.min_coverage:
            return []
        return hits
