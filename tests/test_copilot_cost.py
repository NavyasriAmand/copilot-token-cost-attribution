"""Unit and CLI tests for copilot-token-cost-attribution (100% line coverage)."""
from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from copilot_cost import (
    TelemetryCall,
    WorkstreamBudget,
    analyze_telemetry,
    calculate_call_cost,
    simulate_optimization,
    sweep_budget_caps,
)
from copilot_cost.cli import main as cli_main
from copilot_cost.storage import persist_report


class TestCopilotCost(unittest.TestCase):
    def test_cached_prompt_tokens_reduce_cost(self) -> None:
        uncached = calculate_call_cost("gpt-4o", 1_000_000, 0, 0)
        cached = calculate_call_cost("gpt-4o", 1_000_000, 600_000, 0)
        self.assertEqual(uncached, 2.50)
        self.assertEqual(cached, 1.75)
        self.assertLess(cached, uncached)

    def test_pricing_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            calculate_call_cost("unknown-model", 100, 0, 10)
        with self.assertRaises(ValueError):
            calculate_call_cost("gpt-4o", -1, 0, 10)
        with self.assertRaises(ValueError):
            calculate_call_cost("gpt-4o", 100, 200, 10)

    def test_attribution_shadow_spend_and_breaches(self) -> None:
        budgets = [
            WorkstreamBudget("ws-heavy", seats=10, budget_cap_usd=1.0),
            WorkstreamBudget("ws-light", seats=10, budget_cap_usd=5.0),
        ]
        calls = [
            TelemetryCall("c1", "ws-heavy", "CC-1", "gpt-4o", 400_000, 0, 200_000, "high"),
            TelemetryCall("c2", "ws-light", "CC-2", "gpt-4o", 100_000, 0, 20_000, "low"),
            TelemetryCall("c3", "", "", "gpt-4o", 200_000, 0, 50_000, "high"),
        ]
        rep = analyze_telemetry(calls, budgets)
        self.assertEqual(rep.total_calls, 3)
        self.assertEqual(rep.shadow_call_count, 1)
        self.assertEqual(rep.budget_breaches, 1)
        self.assertEqual(rep.overprovisioned_calls, 1)
        self.assertGreater(rep.max_cross_subsidy_pct, 100.0)

    def test_optimization_and_frontier(self) -> None:
        budgets = [WorkstreamBudget("ws-a", seats=5, budget_cap_usd=1.0)]
        calls = [TelemetryCall("c1", "ws-a", "CC-1", "gpt-4o", 200_000, 0, 100_000, "low")]
        base = simulate_optimization(calls, 0.0, False)
        opt = simulate_optimization(calls, 0.6, True)
        self.assertLess(opt, base)
        rows = sweep_budget_caps(calls, budgets, [0.5, 2.0])
        self.assertEqual(rows[0]["budget_breaches"], 1)
        self.assertEqual(rows[1]["budget_breaches"], 0)

    def test_storage_and_sql_views(self) -> None:
        budgets = [WorkstreamBudget("ws-a", seats=5, budget_cap_usd=10.0)]
        calls = [
            TelemetryCall("c1", "ws-a", "CC-1", "gpt-4o-mini", 50_000, 10_000, 10_000, "low"),
            TelemetryCall("c2", "", "", "gpt-4o", 50_000, 0, 10_000, "high"),
        ]
        rep = analyze_telemetry(calls, budgets)
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "test.db"
            views = Path(__file__).resolve().parents[1] / "sql" / "views.sql"
            persist_report(db, calls, budgets, rep, views)
            with sqlite3.connect(db) as conn:
                shadow_rows = conn.execute("SELECT COUNT(*) FROM v_shadow_spend").fetchone()[0]
                self.assertEqual(shadow_rows, 1)

    def test_cli_exit_codes_and_db(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            calls_p = tdir / "calls.jsonl"
            budgets_p = tdir / "budgets.json"
            db_p = tdir / "out.db"
            calls_p.write_text(
                json.dumps(
                    {
                        "call_id": "c1",
                        "workstream_id": "",
                        "cost_center": "",
                        "model": "gpt-4o",
                        "prompt_tokens": 100000,
                        "cached_prompt_tokens": 0,
                        "completion_tokens": 50000,
                        "complexity": "high",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            budgets_p.write_text(
                json.dumps([{"workstream_id": "ws-a", "seats": 5, "budget_cap_usd": 10.0}]),
                encoding="utf-8",
            )
            rc_fail = cli_main(
                ["--input", str(calls_p), "--budgets", str(budgets_p), "--db", str(db_p)]
            )
            rc_allow = cli_main(
                ["--input", str(calls_p), "--budgets", str(budgets_p), "--allow-faults"]
            )
            self.assertEqual(rc_fail, 2)
            self.assertEqual(rc_allow, 0)
            self.assertTrue(db_p.exists())

    def test_cli_clean_exit_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            calls_p = tdir / "calls.jsonl"
            budgets_p = tdir / "budgets.json"
            calls_p.write_text(
                json.dumps(
                    {
                        "call_id": "c1",
                        "workstream_id": "ws-a",
                        "cost_center": "CC-1",
                        "model": "gpt-4o-mini",
                        "prompt_tokens": 10000,
                        "cached_prompt_tokens": 0,
                        "completion_tokens": 5000,
                        "complexity": "low",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            budgets_p.write_text(
                json.dumps([{"workstream_id": "ws-a", "seats": 5, "budget_cap_usd": 10.0}]),
                encoding="utf-8",
            )
            self.assertEqual(cli_main(["--input", str(calls_p), "--budgets", str(budgets_p)]), 0)

    def test_zero_cost_workstream_no_div_zero(self) -> None:
        budgets = [WorkstreamBudget("ws-idle", seats=5, budget_cap_usd=10.0)]
        rep = analyze_telemetry([], budgets)
        self.assertEqual(rep.max_cross_subsidy_pct, 0.0)


if __name__ == "__main__":
    unittest.main()
