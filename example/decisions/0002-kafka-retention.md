# 0002. Keep seven days of events in Kafka

Status: accepted. Date: 2025-04-02.

## Context

Consumers sometimes need to replay events after a bug fix. Longer retention costs more broker storage.

## Decision

Retain seven days of events on every business topic. Long-term history lives in the lakehouse, not in Kafka.

## Reasons

- Seven days covers a bug found on Monday in code released the previous Monday.
- The lakehouse already keeps every event, so Kafka does not need to be the archive.

## Consequences

- Replays older than seven days are rebuilt from lakehouse tables, not from Kafka.
- Topic retention is set in Terraform and changes go through review.
