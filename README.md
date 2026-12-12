# ADR Assistant

Ask your architecture decision records (ADRs) and runbooks a question, and get a short answer with
citations to the exact document and section.

Teams write decision records and then nobody reads them. Months later someone asks "why did we choose
this?" or "what do I do when the table stops updating?", and the answer is buried in a folder. This tool
indexes the Markdown files you already have and answers from them, with every claim cited, superseded
decisions flagged, and an honest "I could not find this" when the records do not say.

```
$ adr-ask "Why did we choose Snowflake?" --docs example

We compared Snowflake, Databricks SQL and Azure Synapse dedicated pools. [1] Separate compute per team
removes contention without copying data. [2] Per-second billing with auto-suspend after 60 seconds keeps
idle cost near zero. [2]

Sources:
[1] decisions/0001-cloud-data-warehouse.md (Context)
[2] decisions/0001-cloud-data-warehouse.md (Reasons)
```

## How it works

1. **Index.** Every Markdown file is split into sections by heading. The decision's status (accepted,
   superseded by ...) is kept with each section.
2. **Retrieve.** BM25 keyword search with light stemming. "Why" questions favour Reasons and Context
   sections; "what do I do" questions favour Steps. If the best match shares only a stray word with the
   question, the tool refuses rather than guess.
3. **Answer.**
   - With `ANTHROPIC_API_KEY` set, Claude writes the answer from the retrieved passages only and must cite
     them. An answer with missing or invalid citations is rejected, and the tool falls back to step 3b.
   - Without a key, an extractive answer is built from the best-matching sentences. It works fully offline.
4. **Flag history.** If the best match is a superseded decision, the answer says so.

## Use it

```bash
pip install -e ".[dev]"
adr-ask "How long do we keep events in Kafka?" --docs example
adr-ask "What do I do when a streaming table stops updating?" --docs example --json
adr-ask --eval evals/questions.yaml --docs example
```

Point `--docs` at your own folder of decision records and runbooks.

### From an AI assistant (MCP)

`adr-mcp --docs path/to/decisions` starts a [Model Context Protocol](https://modelcontextprotocol.io)
server with two tools, `search_decisions` and `ask_decisions`, so an assistant can check your past decisions
before it proposes a design. Claude Desktop configuration:

```json
{
  "mcpServers": {
    "decisions": {
      "command": "/path/to/.venv/bin/adr-mcp",
      "args": ["--docs", "/path/to/decisions"]
    }
  }
}
```

## Evaluation

[`evals/questions.yaml`](evals/questions.yaml) lists questions with the document that should answer them,
plus questions that should be refused. On the fictional sample records:

| Metric | Result |
|---|---|
| Correct document ranked first (hit@1) | 15/15 |
| Correct document in top three (hit@3) | 15/15 |
| Off-topic questions refused | 2/2 |

The sample set is small and was written alongside the code, so treat it as a regression check, not as proof
of accuracy on your records. Add questions from your own team; CI fails if retrieval drops below the bar.

## Status

- Indexing, retrieval, refusals, extractive answers, citation checks, CLI and MCP server: tested (see CI).
- Claude answer mode: the citation check is tested with a stubbed model. A live call has **not yet been run**;
  it needs an API key and is not part of CI.

## Design decisions

See [`docs/adr`](docs/adr). Licence: MIT. Sample records are fictional. Built hands-on with agentic AI tools
working under the rules in [`CLAUDE.md`](CLAUDE.md).
