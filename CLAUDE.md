# Working rules for AI assistants in this repository

This project was built with agentic AI tools working under these rules.

## Never

- Return an answer without citations, or accept citations that do not point at a retrieved passage.
- Tune retrieval to the evaluation set by special-casing its questions.
- Put real company decision records, credentials or personal data in any file. Samples are fictional.
- Commit or push without being asked.

## Always

- Add an evaluation question for every retrieval change, including one that should be refused.
- Run `ruff check .`, `ruff format --check .`, `pytest` and the evaluation after changes, and report results.
- Record a new or changed design decision in `docs/adr`.
- Mark anything not tested against a real system as untested in the README.

## Style

Plain British English, short sentences, no marketing language.
