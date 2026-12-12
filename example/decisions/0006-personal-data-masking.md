# 0006. Mask personal data with warehouse masking policies

Status: accepted. Date: 2025-09-03.

## Context

Analysts need customer counts and segments, but most do not need names, emails or full postcodes.

## Decision

Apply masking policies to personal data columns. Only the customer service role sees unmasked values.
Postcodes show the outward code only.

## Reasons

- The rule is enforced by the warehouse whatever query is run, including from AI tools.
- No need for separate masked copies of tables.

## Consequences

- New personal data columns must be tagged and given a policy before release.
- Access to the unmasked role is reviewed every quarter.
