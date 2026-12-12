"""Load Markdown decision records and runbooks, and split them into sections."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_HEADING = re.compile(r"^(#{1,3})\s+(.*)$")
_STATUS = re.compile(r"^Status:\s*([^.\n]+)", re.IGNORECASE | re.MULTILINE)


@dataclass(frozen=True)
class Passage:
    id: str  # e.g. decisions/0003-open-table-format.md#reasons
    doc: str  # path relative to the corpus root
    title: str  # document title (first heading)
    section: str  # section heading
    status: str  # accepted, superseded by 0003, ... or "" for runbooks
    text: str

    @property
    def label(self) -> str:
        return f"{self.title}, section '{self.section}'"


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def split_markdown(text: str, doc: str) -> list[Passage]:
    lines = text.splitlines()
    title = next((m.group(2).strip() for m in map(_HEADING.match, lines) if m), Path(doc).stem)
    status_match = _STATUS.search(text)
    status = status_match.group(1).strip() if status_match else ""

    passages, section, buf = [], "Overview", []

    def flush():
        body = "\n".join(buf).strip()
        if body:
            passages.append(Passage(f"{doc}#{_slug(section)}", doc, title, section, status, body))

    for line in lines:
        m = _HEADING.match(line)
        if m:
            if len(m.group(1)) == 1:
                continue  # the document title, kept separately
            flush()
            section, buf = m.group(2).strip(), []
        else:
            buf.append(line)
    flush()
    return passages


def load_corpus(root: str | Path) -> list[Passage]:
    root = Path(root)
    passages = []
    for path in sorted(root.rglob("*.md")):
        passages.extend(split_markdown(path.read_text(), str(path.relative_to(root))))
    if not passages:
        raise ValueError(f"No Markdown sections found under {root}")
    return passages
