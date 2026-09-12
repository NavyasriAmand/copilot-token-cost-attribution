# ADR-003: Subtract Cached Prompt Tokens and Flag Overprovisioned Low-Complexity Calls

## Status
Accepted

## Context
During Experiment 2, an initial pricing implementation billed `prompt_tokens` at full rate and added `cached_prompt_tokens` on top, causing prompt caching to appear more expensive than uncached calls. Meanwhile, low-complexity triage and briefing prompts routed to `gpt-4o` inflated spend unnecessarily.

## Decision
Compute `uncached_prompt = prompt_tokens - cached_prompt_tokens` before applying full vs. 50% cached rates, and emit `OVERPROVISIONED_MODEL` findings for low-complexity calls hitting `gpt-4o`.

## Consequences
Optimization simulations accurately quantify combined caching and `gpt-4o-mini` routing savings.
