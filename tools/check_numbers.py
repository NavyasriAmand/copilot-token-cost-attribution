"""Verify every metric in docs/metrics.json appears verbatim in README.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    metrics = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    keys = [
        "tests_total",
        "coverage_line_pct",
        "total_calls",
        "total_cost_usd",
        "attributed_cost_usd",
        "shadow_spend_usd",
        "shadow_call_count",
        "shadow_share_pct",
        "max_cross_subsidy_pct",
        "budget_breaches_at_1x",
        "overprovisioned_calls",
        "cache_only_cost_usd",
        "cache_savings_pct",
        "mini_only_cost_usd",
        "mini_savings_pct",
        "combined_cost_usd",
        "combined_savings_pct",
    ]
    missing: list[str] = []
    for k in keys:
        val = metrics[k]
        candidates = [str(val)]
        if isinstance(val, float):
            candidates.append(f"{val:.2f}")
            candidates.append(f"{val:.1f}")
        if not any(c in readme for c in candidates):
            missing.append(f"{k}={val}")
    if missing:
        print("README metric drift detected:", ", ".join(missing))
        return 1
    print(f"README receipts verified: all {len(keys)} metrics matched.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
