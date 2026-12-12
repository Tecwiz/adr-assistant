# Runbook: month-end reporting

## Before month end

- Scale the finance warehouse up one size on the last working day at 6pm.
- Freeze changes to finance mart models from two working days before month end.

## On the day

1. Confirm the overnight dbt run finished and all tests passed.
2. Check the revenue reconciliation report matches the finance system within 0.1 percent.
3. Tell finance the data is ready in the reporting channel.

## Afterwards

Scale the finance warehouse back down on the third working day.
