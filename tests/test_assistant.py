import asyncio
import json
from pathlib import Path

import pytest

from adr_assistant import answer as answer_module
from adr_assistant.answer import NOT_FOUND, answer, citations_valid
from adr_assistant.cli import main
from adr_assistant.corpus import load_corpus, split_markdown
from adr_assistant.evaluate import evaluate
from adr_assistant.retrieve import Retriever, stem

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def retriever():
    return Retriever(load_corpus(ROOT / "example"))


def test_markdown_is_split_into_sections_with_status():
    text = (
        "# 0009. Title\n\nStatus: superseded by 0010. Date: 2026-01-01.\n\n## Context\n\nWhy.\n\n## Decision\n\nWhat."
    )
    passages = split_markdown(text, "d.md")
    assert [p.section for p in passages] == ["Overview", "Context", "Decision"]
    assert passages[1].status == "superseded by 0010"
    assert passages[2].id == "d.md#decision"


def test_stemmer_matches_common_word_forms():
    assert stem("compared") == stem("compare") == stem("comparing")
    assert stem("warehouses") == stem("warehouse")
    assert stem("policies") == stem("policy")


def test_answers_cite_the_right_record(retriever):
    result = answer("Why can't I apply Terraform to production from my laptop?", retriever, use_llm=False)
    assert result.found
    assert result.citations[0]["doc"] == "decisions/0005-terraform-state.md"
    assert citations_valid(result.text, len(result.citations))


def test_why_questions_use_the_reasons(retriever):
    result = answer("Why did we choose Snowflake?", retriever, use_llm=False)
    assert "Separate compute per team" in result.text


def test_superseded_decisions_are_flagged(retriever):
    result = answer("Do we load orders with a nightly batch?", retriever, use_llm=False)
    assert "superseded by 0003" in result.text


@pytest.mark.parametrize("question", ["What is the office wifi password?", "Who won the football last night?", ""])
def test_off_topic_questions_are_refused(retriever, question):
    result = answer(question, retriever, use_llm=False)
    assert not result.found
    assert result.text == NOT_FOUND


def test_answers_without_valid_citations_are_not_trusted(retriever, monkeypatch):
    monkeypatch.setattr(answer_module, "_llm", lambda q, hits: "Because we said so.")
    result = answer("How long do we keep events in Kafka?", retriever)
    assert result.mode == "extractive"
    monkeypatch.setattr(answer_module, "_llm", lambda q, hits: "Seven days [1], see also [9].")
    assert answer("How long do we keep events in Kafka?", retriever).mode == "extractive"
    monkeypatch.setattr(answer_module, "_llm", lambda q, hits: "Seven days of events are kept [1].")
    assert answer("How long do we keep events in Kafka?", retriever).mode == "claude"


def test_evaluation_set_passes(retriever):
    report = evaluate(retriever, ROOT / "evals" / "questions.yaml")
    assert report["hit@3"] == 1.0
    assert report["hit@1"] >= 0.8
    assert report["refusal_accuracy"] == 1.0


def test_cli_answers_and_evaluates(capsys):
    assert main(["How long do we keep events in Kafka?", "--docs", str(ROOT / "example"), "--offline", "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["citations"][0]["doc"] == "decisions/0002-kafka-retention.md"
    assert main(["--eval", str(ROOT / "evals" / "questions.yaml"), "--docs", str(ROOT / "example")]) == 0


def test_mcp_server_tools(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from adr_assistant.mcp_server import build_server

    server = build_server(str(ROOT / "example"))
    names = {t.name for t in asyncio.run(server.list_tools())}
    assert names == {"search_decisions", "ask_decisions"}
    result = asyncio.run(server.call_tool("ask_decisions", {"question": "Who can see unmasked email addresses?"}))
    payload = json.loads(result.content[0].text)
    assert payload["found"] and payload["citations"][0]["doc"] == "decisions/0006-personal-data-masking.md"
