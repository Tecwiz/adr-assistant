# 0004. Use dbt for warehouse transformations

Status: accepted. Date: 2025-07-01.

## Context

Transformations lived in stored procedures with no tests and no lineage. Analysts could not see where a
number came from.

## Decision

Build all warehouse transformations as dbt models in three layers: staging, intermediate and marts.

## Reasons

- Version control, code review and automated tests for every model.
- Lineage and documentation generated from the code.
- Analysts already know SQL, so the learning curve is short.

## Consequences

- Stored procedures are retired as each report moves to dbt.
- Every mart model needs at least a uniqueness and a not-null test on its key.
