# 0002. Citations or nothing

Status: accepted

## Context

An assistant that answers architecture questions without sources will eventually state a wrong decision
with confidence, and people will act on it.

## Decision

Every answer cites numbered passages. A model-written answer is accepted only if it cites at least one
passage and every citation points at a passage that was actually retrieved. Otherwise the tool falls back
to an extractive answer built from the passages themselves. When nothing relevant is found, it says so.

## Consequences

- Answers are shorter and plainer, but every claim can be checked in seconds.
- A citation check proves the answer points at real sources, not that it summarises them correctly. Review
  model answers on your own records before relying on them.
