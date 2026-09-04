"""Deterministic Azure OpenAI and Copilot token-weighted cost attribution."""

from copilot_cost.engine import (
    AttributionReport,
    Finding,
    TelemetryCall,
    WorkstreamBudget,
    analyze_telemetry,
    simulate_optimization,
    sweep_budget_caps,
)
from copilot_cost.pricing import MODEL_RATES, calculate_call_cost

__all__ = [
    "AttributionReport",
    "Finding",
    "MODEL_RATES",
    "TelemetryCall",
    "WorkstreamBudget",
    "analyze_telemetry",
    "calculate_call_cost",
    "simulate_optimization",
    "sweep_budget_caps",
]
