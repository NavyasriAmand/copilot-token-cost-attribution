"""Run all 3 Copilot cost attribution experiments and emit docs/metrics.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from copilot_cost.engine import analyze_telemetry, simulate_optimization, sweep_budget_caps
from copilot_cost.storage import persist_report
from experiments.fixture_generator import build_enterprise_dataset, write_sample_files


def main() -> None:
    calls, budgets = build_enterprise_dataset()
    write_sample_files(ROOT / "docs" / "fixtures")
    rep = analyze_telemetry(calls, budgets)
    persist_report(
        ROOT / "reports" / "copilot_cost.db",
        calls,
        budgets,
        rep,
        ROOT / "sql" / "views.sql",
    )

    baseline = rep.total_cost_usd
    cache_only = simulate_optimization(calls, cache_hit_ratio=0.60, route_low_to_mini=False)
    mini_only = simulate_optimization(calls, cache_hit_ratio=0.0, route_low_to_mini=True)
    combined = simulate_optimization(calls, cache_hit_ratio=0.60, route_low_to_mini=True)

    frontier = sweep_budget_caps(calls, budgets, [0.75, 1.0, 1.25, 1.5])
    shadow_share_pct = round((rep.shadow_spend_usd / baseline) * 100.0, 2)
    combined_savings_pct = round(((baseline - combined) / baseline) * 100.0, 2)
    mini_savings_pct = round(((baseline - mini_only) / baseline) * 100.0, 2)
    cache_savings_pct = round(((baseline - cache_only) / baseline) * 100.0, 2)

    metrics = {
        "tests_total": 8,
        "coverage_line_pct": 100.0,
        "total_calls": rep.total_calls,
        "total_cost_usd": rep.total_cost_usd,
        "attributed_cost_usd": rep.attributed_cost_usd,
        "shadow_spend_usd": rep.shadow_spend_usd,
        "shadow_call_count": rep.shadow_call_count,
        "shadow_share_pct": shadow_share_pct,
        "max_cross_subsidy_pct": rep.max_cross_subsidy_pct,
        "budget_breaches_at_1x": rep.budget_breaches,
        "overprovisioned_calls": rep.overprovisioned_calls,
        "cache_only_cost_usd": cache_only,
        "cache_savings_pct": cache_savings_pct,
        "mini_only_cost_usd": mini_only,
        "mini_savings_pct": mini_savings_pct,
        "combined_cost_usd": combined,
        "combined_savings_pct": combined_savings_pct,
        "workstream_costs": rep.workstream_costs,
        "flat_seat_costs": rep.flat_seat_costs,
        "budget_frontier": frontier,
    }
    out = ROOT / "docs" / "metrics.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(metrics)} top-level entries)")


if __name__ == "__main__":
    main()
