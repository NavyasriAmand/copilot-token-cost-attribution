# ADR-001: Token-Weighted Chargeback Over Flat Per-Seat Allocation

## Status
Accepted

## Context
Enterprise Copilot and Azure OpenAI rollouts often split monthly API bills equally by seat count. Because agentic RAG workloads generate 4x to 6x more completion tokens per seat than drafting teams, flat splits distort workstream economics and mask runaway prompts.

## Decision
Attribute every API call strictly by `(uncached_prompt_tokens, cached_prompt_tokens, completion_tokens)` multiplied by its model rate table, and report flat-seat cross-subsidy distortion explicitly alongside actual spend.

## Consequences
Light teams stop subsidizing heavy pipelines, and TPMs gain deterministic chargeback figures backed by SQLite audit views.
