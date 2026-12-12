"""MCP server, so AI assistants can consult the decision records with citations.

adr-mcp --docs path/to/decisions
"""

from __future__ import annotations

import argparse

from mcp.server.mcpserver import MCPServer

from .answer import answer
from .corpus import load_corpus
from .retrieve import Retriever


def build_server(docs: str) -> MCPServer:
    retriever = Retriever(load_corpus(docs))
    server = MCPServer(
        "adr-assistant",
        instructions=(
            "Consult the organisation's architecture decision records and runbooks before proposing designs. "
            "Quote the cited document when you rely on a decision, and check whether it has been superseded."
        ),
    )

    @server.tool()
    def search_decisions(query: str, k: int = 4) -> dict:
        """Find the decision record and runbook sections most relevant to a question."""
        hits = retriever.search(query, k)
        return {
            "query": query,
            "results": [
                {
                    "id": h.passage.id,
                    "document": h.passage.title,
                    "section": h.passage.section,
                    "status": h.passage.status,
                    "score": round(h.score, 2),
                    "text": h.passage.text,
                }
                for h in hits
            ],
        }

    @server.tool()
    def ask_decisions(question: str) -> dict:
        """Answer a question from the decision records, with numbered citations."""
        result = answer(question, retriever)
        return {"answer": result.text, "found": result.found, "mode": result.mode, "citations": result.citations}

    return server


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", default="docs")
    build_server(parser.parse_args().docs).run(transport="stdio")


if __name__ == "__main__":
    main()
