"""CLI governance gate for Copilot token cost attribution."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from copilot_cost.engine import TelemetryCall, WorkstreamBudget, analyze_telemetry
from copilot_cost.storage import persist_report


def load_calls(path: Path) -> list[TelemetryCall]:
    calls: list[TelemetryCall] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            calls.append(TelemetryCall(**obj))
    return calls


def load_budgets(path: Path) -> list[WorkstreamBudget]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [WorkstreamBudget(**item) for item in raw]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Copilot token cost attribution gate")
    parser.add_argument("--input", required=True, type=Path, help="Path to telemetry JSONL")
    parser.add_argument("--budgets", required=True, type=Path, help="Path to budgets JSON")
    parser.add_argument("--db", type=Path, default=None, help="Optional SQLite output path")
    parser.add_argument("--allow-faults", action="store_true", help="Exit 0 even on violations")
    args = parser.parse_args(argv)

    calls = load_calls(args.input)
    budgets = load_budgets(args.budgets)
    report = analyze_telemetry(calls, budgets)
    if args.db is not None:
        views = Path(__file__).resolve().parents[2] / "sql" / "views.sql"
        persist_report(args.db, calls, budgets, report, views)

    summary = {
        "total_calls": report.total_calls,
        "total_cost_usd": report.total_cost_usd,
        "attributed_cost_usd": report.attributed_cost_usd,
        "shadow_spend_usd": report.shadow_spend_usd,
        "shadow_call_count": report.shadow_call_count,
        "max_cross_subsidy_pct": report.max_cross_subsidy_pct,
        "budget_breaches": report.budget_breaches,
        "overprovisioned_calls": report.overprovisioned_calls,
    }
    print(json.dumps(summary, indent=2))
    has_blocking = report.shadow_call_count > 0 or report.budget_breaches > 0
    if has_blocking and not args.allow_faults:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
