# ADR-002: Treat Untagged Shadow Spend as a Blocking CI Violation

## Status
Accepted

## Context
Pilot teams frequently deploy shared API keys without `workstream_id` or `cost_center` metadata. When untagged spend is silently rolled into a shared overhead bucket, leadership cannot enforce FinOps accountability.

## Decision
Emit an `UNATTRIBUTED_SHADOW_SPEND` finding for any call missing a registered `workstream_id` or `cost_center`, and exit with code `2` in CLI governance mode unless `--allow-faults` is explicitly passed.

## Consequences
CI pipelines and FinOps nightly jobs immediately block unowned API keys before month-end invoice surprises accumulate.
