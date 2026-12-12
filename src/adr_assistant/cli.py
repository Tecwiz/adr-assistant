"""Command line: ask a question, or run the evaluation set.

adr-ask "Why did we choose Snowflake?" --docs example
adr-ask --eval evals/questions.yaml --docs example
"""

from __future__ import annotations

import argparse
import json
import sys

from .answer import answer
from .corpus import load_corpus
from .evaluate import evaluate
from .retrieve import Retriever


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="adr-ask", description="Ask your architecture decision records.")
    parser.add_argument("question", nargs="?")
    parser.add_argument("--docs", default="docs", help="folder of Markdown decision records and runbooks")
    parser.add_argument("--k", type=int, default=4, help="passages to retrieve")
    parser.add_argument("--offline", action="store_true", help="never call Claude, even if a key is set")
    parser.add_argument("--eval", help="question set to evaluate retrieval against")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args(argv)

    retriever = Retriever(load_corpus(args.docs))
    if args.eval:
        report = evaluate(retriever, args.eval)
        print(json.dumps(report, indent=2))
        passed = report["hit@3"] == 1.0 and report["hit@1"] >= 0.8 and report["refusal_accuracy"] in (None, 1.0)
        return 0 if passed else 1
    if not args.question:
        parser.error("ask a question, or use --eval")
    result = answer(args.question, retriever, args.k, use_llm=not args.offline)
    if args.json:
        print(json.dumps(result.__dict__, indent=2))
    else:
        print(result.to_markdown())
    return 0


if __name__ == "__main__":
    sys.exit(main())
