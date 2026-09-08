"""Deterministic telemetry and workstream budget generator for FinOps experiments."""
from __future__ import annotations

import json
from pathlib import Path

from copilot_cost.engine import TelemetryCall, WorkstreamBudget


def build_enterprise_dataset() -> tuple[list[TelemetryCall], list[WorkstreamBudget]]:
    """Generate 258 deterministic Copilot API calls across 5 workstreams plus shadow spend."""
    budgets = [
        WorkstreamBudget("ws-agentic-rag", seats=18, budget_cap_usd=65.0),
        WorkstreamBudget("ws-code-review", seats=20, budget_cap_usd=40.0),
        WorkstreamBudget("ws-support-triage", seats=22, budget_cap_usd=25.0),
        WorkstreamBudget("ws-exec-briefings", seats=15, budget_cap_usd=18.0),
        WorkstreamBudget("ws-hr-drafting", seats=25, budget_cap_usd=15.0),
    ]
    profiles = [
        # (workstream, cost_center, count, model, prompt_tok, cached_tok, comp_tok, complexity)
        ("ws-agentic-rag", "CC-410", 60, "gpt-4o", 180_000, 18_000, 95_000, "high"),
        ("ws-code-review", "CC-420", 50, "o3-mini", 90_000, 9_000, 48_000, "high"),
        ("ws-support-triage", "CC-430", 50, "gpt-4o", 60_000, 0, 28_000, "low"),
        ("ws-exec-briefings", "CC-440", 40, "gpt-4o", 45_000, 4_500, 18_000, "low"),
        ("ws-hr-drafting", "CC-450", 40, "gpt-4o-mini", 32_000, 3_200, 12_000, "low"),
    ]
    calls: list[TelemetryCall] = []
    idx = 1
    for ws, cc, count, model, p_tok, c_tok, cmp_tok, comp in profiles:
        for i in range(count):
            calls.append(
                TelemetryCall(
                    call_id=f"call-{idx:04d}",
                    workstream_id=ws,
                    cost_center=cc,
                    model=model,
                    prompt_tokens=p_tok + (i % 5) * 2_000,
                    cached_prompt_tokens=c_tok,
                    completion_tokens=cmp_tok + (i % 4) * 1_500,
                    complexity=comp,
                )
            )
            idx += 1

    # 18 untagged shadow calls from ad-hoc pilot keys
    for i in range(18):
        calls.append(
            TelemetryCall(
                call_id=f"shadow-{i + 1:03d}",
                workstream_id="" if i % 2 == 0 else "ws-unregistered-pilot",
                cost_center="" if i % 3 == 0 else "CC-999",
                model="gpt-4o",
                prompt_tokens=140_000,
                cached_prompt_tokens=0,
                completion_tokens=72_000,
                complexity="high",
            )
        )
    return calls, budgets


def write_sample_files(out_dir: Path) -> None:
    calls, budgets = build_enterprise_dataset()
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "telemetry_sample.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        for c in calls:
            fh.write(json.dumps(c.__dict__) + "\n")
    (out_dir / "budgets_sample.json").write_text(
        json.dumps([b.__dict__ for b in budgets], indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    write_sample_files(Path("docs/fixtures"))
