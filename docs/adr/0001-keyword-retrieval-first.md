# 0001. Start with keyword retrieval, not embeddings

Status: accepted

## Context

Decision records are short, use consistent vocabulary (product names, "retention", "masking"), and are
read by people who need to trust where an answer came from. Embedding search needs a model, either
downloaded or called over an API, and its rankings are harder to explain.

## Decision

Use BM25 keyword retrieval with a small stemmer and section-aware boosts, plus a refusal rule when the best
passage covers too little of the question.

## Consequences

- Runs offline, instantly, with no model or key.
- Misses paraphrases that share no words with the records. If evaluation on a real corpus shows this, add
  embeddings as a second retriever and merge the rankings. The evaluation set will show whether it helps.
