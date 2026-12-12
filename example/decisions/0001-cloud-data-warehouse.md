# 0001. Use Snowflake as the analytics warehouse

Status: accepted. Date: 2025-03-10.

## Context

Reporting ran on an on-premises SQL Server that hit its storage limit twice a year. Finance and marketing
needed separate compute so month-end reporting did not slow down marketing analysis. We compared Snowflake,
Databricks SQL and Azure Synapse dedicated pools.

## Decision

Use Snowflake as the analytics warehouse, with one virtual warehouse per workload: finance, marketing and
data engineering.

## Reasons

- Separate compute per team removes contention without copying data.
- Per-second billing with auto-suspend after 60 seconds keeps idle cost near zero.
- Role-based access and masking policies cover our personal data rules without a separate tool.
- Databricks was stronger for machine learning but needed more platform engineering than the team had.

## Consequences

- Warehouse sizes are reviewed monthly against the cost dashboard.
- Machine learning work stays on the existing notebook platform for now.
