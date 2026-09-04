"""SQLite ledger persistence and SQL view loader for Copilot cost attribution."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from copilot_cost.engine import AttributionReport, TelemetryCall, WorkstreamBudget
from copilot_cost.pricing import calculate_call_cost


def persist_report(
    db_path: Path,
    calls: list[TelemetryCall],
    budgets: list[WorkstreamBudget],
    report: AttributionReport,
    views_sql_path: Path | None = None,
) -> None:
    """Write telemetry calls, workstream budgets, and findings into SQLite."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(
            """
            DROP TABLE IF EXISTS telemetry_calls;
            DROP TABLE IF EXISTS workstream_budgets;
            DROP TABLE IF EXISTS attribution_findings;
            CREATE TABLE telemetry_calls (
                call_id TEXT PRIMARY KEY,
                workstream_id TEXT NOT NULL,
                cost_center TEXT NOT NULL,
                model TEXT NOT NULL,
                prompt_tokens INTEGER NOT NULL,
                cached_prompt_tokens INTEGER NOT NULL,
                completion_tokens INTEGER NOT NULL,
                complexity TEXT NOT NULL,
                cost_usd REAL NOT NULL
            );
            CREATE TABLE workstream_budgets (
                workstream_id TEXT PRIMARY KEY,
                seats INTEGER NOT NULL,
                budget_cap_usd REAL NOT NULL
            );
            CREATE TABLE attribution_findings (
                code TEXT NOT NULL,
                workstream_id TEXT NOT NULL,
                call_id TEXT NOT NULL,
                detail TEXT NOT NULL,
                impact_usd REAL NOT NULL
            );
            """
        )
        conn.executemany(
            "INSERT INTO telemetry_calls VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    c.call_id,
                    c.workstream_id,
                    c.cost_center,
                    c.model,
                    c.prompt_tokens,
                    c.cached_prompt_tokens,
                    c.completion_tokens,
                    c.complexity,
                    calculate_call_cost(
                        c.model, c.prompt_tokens, c.cached_prompt_tokens, c.completion_tokens
                    ),
                )
                for c in calls
            ],
        )
        conn.executemany(
            "INSERT INTO workstream_budgets VALUES (?, ?, ?)",
            [(b.workstream_id, b.seats, b.budget_cap_usd) for b in budgets],
        )
        conn.executemany(
            "INSERT INTO attribution_findings VALUES (?, ?, ?, ?, ?)",
            [(f.code, f.workstream_id, f.call_id, f.detail, f.impact_usd) for f in report.findings],
        )
        if views_sql_path and views_sql_path.exists():
            conn.executescript(views_sql_path.read_text(encoding="utf-8"))
