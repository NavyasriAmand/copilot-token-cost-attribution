"""Core token-weighted attribution, shadow-spend detection, and FinOps simulation."""
from __future__ import annotations

from dataclasses import dataclass

from copilot_cost.pricing import calculate_call_cost


@dataclass(frozen=True)
class TelemetryCall:
    call_id: str
    workstream_id: str
    cost_center: str
    model: str
    prompt_tokens: int
    cached_prompt_tokens: int
    completion_tokens: int
    complexity: str = "high"


@dataclass(frozen=True)
class WorkstreamBudget:
    workstream_id: str
    seats: int
    budget_cap_usd: float


@dataclass(frozen=True)
class Finding:
    code: str
    workstream_id: str
    call_id: str
    detail: str
    impact_usd: float


@dataclass(frozen=True)
class AttributionReport:
    total_calls: int
    total_cost_usd: float
    attributed_cost_usd: float
    shadow_spend_usd: float
    shadow_call_count: int
    workstream_costs: dict[str, float]
    flat_seat_costs: dict[str, float]
    max_cross_subsidy_pct: float
    budget_breaches: int
    overprovisioned_calls: int
    findings: list[Finding]


def analyze_telemetry(
    calls: list[TelemetryCall],
    budgets: list[WorkstreamBudget],
    cap_multiplier: float = 1.0,
) -> AttributionReport:
    """Attribute token spend per workstream, detect shadow spend, and audit budget caps."""
    budget_map = {b.workstream_id: b for b in budgets}
    ws_costs: dict[str, float] = {b.workstream_id: 0.0 for b in budgets}
    findings: list[Finding] = []
    total_cost = 0.0
    shadow_cost = 0.0
    shadow_calls = 0
    overprovisioned = 0

    for call in calls:
        cost = calculate_call_cost(
            call.model, call.prompt_tokens, call.cached_prompt_tokens, call.completion_tokens
        )
        total_cost += cost
        if not call.workstream_id or not call.cost_center or call.workstream_id not in budget_map:
            shadow_cost += cost
            shadow_calls += 1
            findings.append(
                Finding(
                    code="UNATTRIBUTED_SHADOW_SPEND",
                    workstream_id=call.workstream_id or "UNASSIGNED",
                    call_id=call.call_id,
                    detail="Missing workstream_id or cost_center chargeback tag",
                    impact_usd=round(cost, 4),
                )
            )
            continue

        ws_costs[call.workstream_id] += cost
        if call.complexity == "low" and call.model == "gpt-4o":
            mini_cost = calculate_call_cost(
                "gpt-4o-mini",
                call.prompt_tokens,
                call.cached_prompt_tokens,
                call.completion_tokens,
            )
            overprovisioned += 1
            findings.append(
                Finding(
                    code="OVERPROVISIONED_MODEL",
                    workstream_id=call.workstream_id,
                    call_id=call.call_id,
                    detail="Low-complexity request routed to gpt-4o instead of gpt-4o-mini",
                    impact_usd=round(cost - mini_cost, 4),
                )
            )

    attributed_cost = sum(ws_costs.values())
    total_seats = sum(b.seats for b in budgets) or 1
    flat_seat_costs = {
        b.workstream_id: round(attributed_cost * (b.seats / total_seats), 4)
        for b in budgets
    }
    ws_costs_rounded = {k: round(v, 4) for k, v in ws_costs.items()}

    max_distortion = 0.0
    for ws_id, actual in ws_costs_rounded.items():
        flat = flat_seat_costs[ws_id]
        if actual > 0:
            distortion = abs(flat - actual) / actual * 100.0
            if distortion > max_distortion:
                max_distortion = distortion

    budget_breaches = 0
    for b in budgets:
        cap = round(b.budget_cap_usd * cap_multiplier, 4)
        actual = ws_costs_rounded[b.workstream_id]
        if actual > cap:
            budget_breaches += 1
            findings.append(
                Finding(
                    code="BUDGET_CAP_EXCEEDED",
                    workstream_id=b.workstream_id,
                    call_id="SUMMARY",
                    detail=f"Spend {actual:.2f} USD exceeds cap {cap:.2f} USD",
                    impact_usd=round(actual - cap, 4),
                )
            )

    return AttributionReport(
        total_calls=len(calls),
        total_cost_usd=round(total_cost, 4),
        attributed_cost_usd=round(attributed_cost, 4),
        shadow_spend_usd=round(shadow_cost, 4),
        shadow_call_count=shadow_calls,
        workstream_costs=ws_costs_rounded,
        flat_seat_costs=flat_seat_costs,
        max_cross_subsidy_pct=round(max_distortion, 2),
        budget_breaches=budget_breaches,
        overprovisioned_calls=overprovisioned,
        findings=findings,
    )


def simulate_optimization(
    calls: list[TelemetryCall],
    cache_hit_ratio: float = 0.0,
    route_low_to_mini: bool = False,
) -> float:
    """Return total USD spend under counterfactual prompt caching and mini-model routing."""
    total = 0.0
    for call in calls:
        model = "gpt-4o-mini" if (route_low_to_mini and call.complexity == "low") else call.model
        cached = max(call.cached_prompt_tokens, int(call.prompt_tokens * cache_hit_ratio))
        total += calculate_call_cost(model, call.prompt_tokens, cached, call.completion_tokens)
    return round(total, 4)


def sweep_budget_caps(
    calls: list[TelemetryCall],
    budgets: list[WorkstreamBudget],
    multipliers: list[float],
) -> list[dict[str, float | int]]:
    """Measure breaching workstreams and overage USD across budget-cap multipliers."""
    rows: list[dict[str, float | int]] = []
    for mult in multipliers:
        rep = analyze_telemetry(calls, budgets, cap_multiplier=mult)
        overage = sum(f.impact_usd for f in rep.findings if f.code == "BUDGET_CAP_EXCEEDED")
        rows.append(
            {
                "cap_multiplier": mult,
                "budget_breaches": rep.budget_breaches,
                "overage_usd": round(overage, 4),
            }
        )
    return rows
