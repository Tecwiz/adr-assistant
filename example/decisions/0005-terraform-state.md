# 0005. Keep Terraform state in a locked remote backend per environment

Status: accepted. Date: 2025-08-12.

## Context

Two engineers applied changes at the same time and corrupted shared state.

## Decision

Store Terraform state remotely, one state file per environment, with state locking enabled. Only the
pipeline applies changes to production.

## Reasons

- Locking prevents two applies at once.
- Separate state per environment limits the damage of a mistake.
- Applying only from the pipeline gives an audit trail and a reviewed plan.

## Consequences

- Engineers can plan locally but cannot apply to production from a laptop.
- Secrets are never written to state: keys are created and rotated outside Terraform.
