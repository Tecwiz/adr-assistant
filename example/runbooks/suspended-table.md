# Runbook: a streaming table has stopped updating

## Symptoms

The table's latest event time is more than 30 minutes old, or the table status shows it as suspended.

## Likely causes

- A breaking schema change was published to the topic.
- The service account lost permission to write to object storage.
- The catalogue integration credentials expired.

## Steps

1. Check the table status and the error message in the streaming platform.
2. If the error mentions schema, compare the latest schema version with the previous one. Roll the producer
   back, or publish a compatible schema that restores the removed field.
3. If the error mentions access, check the storage role and its trust policy, then resume the table.
4. Once resumed, confirm new rows arrive within 15 minutes and check row counts against the topic.

## Escalation

If the table is not updating within one hour, page the data platform on-call engineer.
