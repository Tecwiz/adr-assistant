# 0003. Land streaming data as Apache Iceberg tables

Status: accepted. Date: 2025-06-18.

## Context

Streaming data was copied into the warehouse by one connector per topic. Each connector had to be sized,
monitored and paid for, and each team that wanted the data needed another copy.

## Decision

Publish topics as Apache Iceberg tables in our own object storage, registered in a shared catalogue, and let
the warehouse and other engines read them in place.

## Reasons

- One copy of the data in an open format, readable by several engines.
- Storage stays in our account and under our encryption keys.
- No per-topic connector to run.

## Consequences

- The landing tables have a single writer. Nothing else may write to them.
- Every published topic must use full schema compatibility, because a breaking change can stop a table updating.
