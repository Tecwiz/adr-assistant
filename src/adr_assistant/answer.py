"""Answer a question from the records, always with citations.

With ANTHROPIC_API_KEY set, Claude writes the answer from the retrieved
passages only, citing them as [1], [2]. Answers whose citations do not point at
a retrieved passage are rejected. Without a key, an extractive answer is built
from the best-matching sentences, so the tool still works offline.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from .retrieve import Hit, Retriever, preferred_sections, tokens

NOT_FOUND = "I could not find this in the decision records or runbooks."

PROMPT = """Answer the question using only the numbered passages from our architecture decision records
and runbooks. Cite every claim with the passage number in square brackets, for example [2].
If a passage belongs to a decision whose status is superseded, say so and prefer the decision that replaced it.
If the passages do not answer the question, reply exactly: {not_found}
Keep the answer under 120 words, in plain British English.

Question: {question}

Passages:
{passages}"""


@dataclass
class Answer:
    question: str
    text: str
    citations: list[dict] = field(default_factory=list)
    mode: str = "extractive"
    found: bool = True

    def to_markdown(self) -> str:
        if not self.found:
            return self.text
        refs = "\n".join(f"[{c['n']}] {c['doc']} ({c['section']})" for c in self.citations)
        return f"{self.text}\n\nSources:\n{refs}"


def _citations(hits: list[Hit]) -> list[dict]:
    return [
        {"n": i, "id": h.passage.id, "doc": h.passage.doc, "section": h.passage.section, "status": h.passage.status}
        for i, h in enumerate(hits, 1)
    ]


def _unwrap(text: str) -> str:
    """Join soft-wrapped Markdown lines, keeping list items and paragraphs separate."""
    out: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        starts_item = re.match(r"^([-*]|\d+\.)\s", stripped) is not None
        if out and stripped and not starts_item and out[-1]:
            out[-1] = f"{out[-1]} {stripped}"
        else:
            out.append(stripped)
    return "\n".join(out)


def _intent_bonus(question: str, section: str) -> float:
    name = section.lower()
    if name not in preferred_sections(question):
        return 0.0
    # For "why", the stated reasons beat the background context.
    return 2.0 if name in {"reasons", "steps"} else 1.0


def _extractive(question: str, hits: list[Hit], max_sentences: int = 3) -> str:
    q = set(tokens(question))
    scored = []
    for n, hit in enumerate(hits, 1):
        bonus = _intent_bonus(question, hit.passage.section)
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", _unwrap(hit.passage.text)):
            s = sentence.strip(" -*")
            if len(s) < 12:
                continue
            overlap = len(q & set(tokens(s)))
            if overlap or bonus:
                scored.append((overlap + bonus + (0.5 if n == 1 else 0), n, s))
    scored.sort(key=lambda x: -x[0])
    chosen = scored[:max_sentences] or [(0, 1, hits[0].passage.text.split("\n")[0])]
    lines = [f"{s.rstrip('.')}. [{n}]" for _, n, s in chosen]
    top = hits[0].passage
    if top.status.lower().startswith("superseded"):
        lines.append(f"Note: '{top.title}' is {top.status}. [1]")
    return " ".join(lines)


def _llm(question: str, hits: list[Hit]) -> str | None:  # pragma: no cover - needs an API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    import anthropic

    passages = "\n\n".join(
        f"[{i}] {h.passage.title} | section: {h.passage.section} | "
        f"status: {h.passage.status or 'n/a'}\n{h.passage.text}"
        for i, h in enumerate(hits, 1)
    )
    reply = anthropic.Anthropic().messages.create(
        model=os.environ.get("ADR_ASSISTANT_MODEL", "claude-sonnet-5-5"),
        max_tokens=500,
        messages=[
            {"role": "user", "content": PROMPT.format(question=question, passages=passages, not_found=NOT_FOUND)}
        ],
    )
    return "".join(b.text for b in reply.content if b.type == "text").strip()


def citations_valid(text: str, count: int) -> bool:
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", text)}
    return bool(cited) and all(1 <= n <= count for n in cited)


def answer(question: str, retriever: Retriever, k: int = 4, use_llm: bool = True) -> Answer:
    hits = retriever.search(question, k)
    if not hits:
        return Answer(question, NOT_FOUND, found=False)
    citations = _citations(hits)
    text = _llm(question, hits) if use_llm else None
    if text is not None:
        if text.strip() == NOT_FOUND:
            return Answer(question, NOT_FOUND, mode="claude", found=False)
        if citations_valid(text, len(hits)):
            return Answer(question, text, citations, mode="claude")
        # An answer without valid citations is not trusted: fall back to extractive.
    return Answer(question, _extractive(question, hits), citations, mode="extractive")
