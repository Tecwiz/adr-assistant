# 0007. AI assistants get read-only, governed data access

Status: accepted. Date: 2026-02-20.

## Context

Teams want to ask questions of the data through AI assistants. An assistant will run whatever SQL it writes
and can be misled by text inside the data.

## Decision

AI assistants connect only through a governed gateway that allows single read-only queries on approved
schemas, caps result sizes, keeps masking in force and logs every call.

## Reasons

- The same controls apply to people and to AI, so there is one access model to audit.
- Result caps stop bulk extraction.
- An audit log shows what the AI actually ran, not just what it said.

## Consequences

- No assistant gets write access or a direct warehouse login.
- Each new assistant use case is reviewed before it gets access to a new schema.
