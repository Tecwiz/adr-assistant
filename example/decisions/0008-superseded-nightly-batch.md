# 0008. Load orders by nightly batch

Status: superseded by 0003. Date: 2024-11-05.

## Context

Order data was needed in reporting by 7am each day.

## Decision

Export orders from the operational database every night at 2am and load them into the warehouse.

## Consequences

- Reports were up to a day old. This was later replaced by streaming (see 0003).
