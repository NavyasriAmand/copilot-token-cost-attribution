![copilot-token-cost-attribution](docs/banner.svg)

# copilot-token-cost-attribution

[![CI](https://github.com/NavyasriAmand/copilot-token-cost-attribution/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/copilot-token-cost-attribution/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-32361C)
![Zero Dependencies](https://img.shields.io/badge/runtime_deps-0-8B8C4F)
![Coverage](https://img.shields.io/badge/coverage-100.0%25-CE5B78)

Deterministic Azure OpenAI and Copilot token-weighted cost attribution, untagged shadow-spend detection, and FinOps routing simulation with SQLite audit views.

## The Structural Impossibility

Enterprise technical program managers running Azure OpenAI, Microsoft 365 Copilot, and GitHub Copilot across 4 to 6 concurrent workstreams routinely allocate monthly AI infrastructure bills using a flat per-seat split. That accounting shortcut fails structurally because LLM spend scales with prompt length, completion verbosity, and model tier rather than headcount. When an agentic RAG pipeline consumes 5x more completion tokens per seat than a drafting team, flat seat allocation forces light teams to cross-subsidize heavy pipelines while untagged pilot keys leak into unowned overhead.

## The Uncomfortable Numbers

Measured across `258` deterministic API calls spanning 5 enterprise workstreams plus untagged pilot traffic (`docs/metrics.json`):

| Metric | Measured Value |
| :--- | :--- |
| Total Portfolio Spend | `$156.2427` USD |
| Attributed Workstream Spend | `$136.9827` USD |
| Untagged Shadow Spend (`UNATTRIBUTED_SHADOW_SPEND`) | `$19.2600` USD (18 calls, `12.33%`) |
| Max Flat-Seat Cross-Subsidy Distortion | `6144.66%` |
| Workstream Budget Breaches at `1.0x` Cap | `1` |
| Overprovisioned Low-Complexity `gpt-4o` Calls | `90` |
| Combined Prompt Caching + Mini-Model Routing Savings | `28.24%` (`$112.1275` USD) |
| Test Suite & Line Coverage | `8` tests, `100.0%` line coverage |

## Quickstart

```bash
git clone https://github.com/NavyasriAmand/copilot-token-cost-attribution.git
cd copilot-token-cost-attribution
make verify
```

Run the governance CLI against the deterministic sample dataset (exits `2` on shadow spend or budget-cap breaches, `0` with `--allow-faults`):

```bash
PYTHONPATH=src python3 -m copilot_cost.cli \
  --input docs/fixtures/telemetry_sample.jsonl \
  --budgets docs/fixtures/budgets_sample.json \
  --db reports/copilot_cost.db
```

## Claim 1: Flat-Seat Allocation Distorts Chargeback and Hides Shadow Spend

Comparing equal per-seat allocation against exact token-weighted attribution across the 5 registered workstreams exposes a peak cross-subsidy distortion of `6144.66%`, while `18` untagged calls leak `$19.2600` USD (`12.33%` of total spend) outside every workstream budget:

| Workstream | Flat Seat Split | Exact Token Attribution | Cross-Subsidy Delta |
| :--- | :--- | :--- | :--- |
| `ws-agentic-rag` | $24.66 | $84.60 | $+59.94 |
| `ws-code-review` | $27.40 | $15.96 | $-11.43 |
| `ws-support-triage` | $30.14 | $23.09 | $-7.04 |
| `ws-exec-briefings` | $20.55 | $12.78 | $-7.77 |
| `ws-hr-drafting` | $34.25 | $0.55 | $-33.70 |

## Claim 2: Prompt Caching and Mini-Model Routing Cut Spend Deterministically

Applying 60% prompt prefix caching alone lowers portfolio spend from `$156.2427` USD to `$142.4190` USD (`8.85%` savings). Routing the `90` low-complexity `gpt-4o` calls to `gpt-4o-mini` lowers spend to `$122.5249` USD (`21.58%` savings). Combining both optimizations reduces spend to `$112.1275` USD (`28.24%` total reduction).


| Optimization Scenario | Total Spend (USD) | Savings vs. Baseline |
| :--- | :--- | :--- |
| Baseline (Unoptimized) | `$156.2427` | `0.00%` |
| 60% Prompt Prefix Caching Only | `$142.4190` | `8.85%` |
| Mini-Model Routing (`low` -> `gpt-4o-mini`) Only | `$122.5249` | `21.58%` |
| Combined Caching + Mini-Model Routing | `$112.1275` | `28.24%` |

Key FinOps takeaway: routing low-complexity workloads away from `gpt-4o` accounts for the largest single cost reduction (`21.58%`), while prompt caching compounds on top of high-complexity agentic RAG contexts to unlock `28.24%` total savings without touching model quality on complex reasoning tasks.

## Claim 3: Budget-Cap Threshold Frontier Controls Overage Exposure

Sweeping workstream cap multipliers from `0.75x` to `1.50x` quantifies how aggressively daily caps catch runaway agentic spend before month-end close:

| Cap Multiplier | Breaching Workstreams | Unbudgeted Overage (USD) |
| :--- | :--- | :--- |
| 0.75x | 2 | $40.20 |
| 1.00x | 1 | $19.60 |
| 1.25x | 1 | $3.35 |
| 1.50x | 0 | $0.00 |

## The Bug the Measurement Found

In `v0.1.0`, `calculate_call_cost()` in `src/copilot_cost/pricing.py` billed `prompt_tokens` at the full uncached rate and added `cached_prompt_tokens` at the 50% rate on top. Running Experiment 2 immediately exposed the defect because enabling 60% prompt caching *increased* total portfolio spend instead of lowering it. Subtracting `cached_prompt_tokens` from `prompt_tokens` before pricing uncached tokens resolved the double-billing bug and locked in a regression test (`test_cached_prompt_tokens_reduce_cost`).

## Architecture

![Architecture](docs/architecture.svg)

Telemetry JSONL records flow through the deterministic pricing table (`pricing.py`), into the workstream attribution and violation detector (`engine.py`), and persist into a local SQLite ledger (`storage.py`) exposed through three SQL views (`v_workstream_spend`, `v_shadow_spend`, `v_model_mix` in `sql/views.sql`).


### SQLite Audit Views (`sql/views.sql`)

Every CLI run with `--db` materializes three deterministic FinOps views ready for Power BI, Excel, or CI reporting:

```sql
-- Inspect exact spend per workstream
SELECT workstream_id, call_count, total_prompt_tokens, total_completion_tokens, total_cost_usd
FROM v_workstream_spend
ORDER BY total_cost_usd DESC;

-- Audit untagged shadow-spend calls blocking chargeback
SELECT call_id, model, prompt_tokens, completion_tokens, cost_usd
FROM v_shadow_spend;
```

## Evidence & Interactive Explorer

![Copilot Cost Attribution Overview](docs/evidence/copilot_cost_attribution_overview.png)

Open the interactive glassmorphic FinOps Explorer on GitHub Pages (`index.html` and `docs/index.html`) to test live workload volume, prompt cache hit rate, mini-model routing, and shadow-traffic sliders alongside interactive Claim tabs and Light/Dark glass modes.

## What This Cannot Measure

- **Prompt quality or task accuracy**: Routing `low` complexity prompts to `gpt-4o-mini` assumes complexity labels were validated offline; this tool measures cost and governance compliance, not answer quality.
- **Enterprise negotiated discounts**: Rate tables reflect published list pricing per 1M tokens rather than private Azure Enterprise Agreement (EA) committed-spend tiers.
- **Real-time streaming cancellation**: The CLI audits completed telemetry batches and blocks CI/FinOps pipelines rather than terminating live HTTP streams mid-generation.

## Layout, Exit Codes, and Reproduction

```text
src/copilot_cost/      Core pricing, attribution engine, SQLite storage, CLI
experiments/           Deterministic fixture generator and 3-experiment runner
sql/views.sql          SQLite FinOps chargeback and shadow-spend views
tests/                 8 unit and CLI tests (100.0% line coverage)
tools/                 Hygiene, lint, coverage, README receipt checker, Pages builder
docs/adr/              3 Architecture Decision Records (ADR-001 through ADR-003)
```

- Exit `0`: Clean attribution with zero shadow spend and zero budget-cap breaches (or `--allow-faults`).
- Exit `2`: Blocking `UNATTRIBUTED_SHADOW_SPEND` or `BUDGET_CAP_EXCEEDED` violations detected.


### Full Reproduction Commands

```bash
# 1. Re-run all 3 FinOps experiments and refresh docs/metrics.json
make experiments

# 2. Regenerate evidence chart and glassmorphic social preview
make evidence

# 3. Rebuild dual interactive glassmorphic GitHub Pages (/ and docs/)
make pages

# 4. Run full hygiene, lint, 100% coverage tests, and README receipt check
make verify
```

## Tech Stack & Architecture Decisions

- **Python 3.12 stdlib + SQLite**: Zero third-party runtime dependencies ensure deterministic execution across Linux, macOS, and Windows (`verify.bat`).
- **ADRs**: See [ADR-001](docs/adr/ADR-001-token-weighted-chargeback-over-flat-seat-split.md), [ADR-002](docs/adr/ADR-002-shadow-spend-blocking-gate.md), and [ADR-003](docs/adr/ADR-003-cached-prompt-subtraction-and-mini-routing.md).

## The Pivot & Future Work

Next iterations can ingest live Azure Monitor Log Analytics exports, enforce per-key token-bucket rate limits prior to `BUDGET_CAP_EXCEEDED` events, and pair `OVERPROVISIONED_MODEL` flags with automated offline eval gates before switching production traffic to `gpt-4o-mini`.
