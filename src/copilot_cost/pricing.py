"""Deterministic per-1M-token pricing table for Azure OpenAI and Copilot models."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelRate:
    model: str
    prompt_per_1m: float
    cached_prompt_per_1m: float
    completion_per_1m: float


MODEL_RATES: dict[str, ModelRate] = {
    "gpt-4o": ModelRate("gpt-4o", 2.50, 1.25, 10.00),
    "gpt-4o-mini": ModelRate("gpt-4o-mini", 0.15, 0.075, 0.60),
    "o3-mini": ModelRate("o3-mini", 1.10, 0.55, 4.40),
}


def calculate_call_cost(
    model: str,
    prompt_tokens: int,
    cached_prompt_tokens: int,
    completion_tokens: int,
) -> float:
    """Compute exact USD cost for a single LLM API call."""
    if model not in MODEL_RATES:
        raise ValueError(f"Unsupported model: {model}")
    if prompt_tokens < 0 or cached_prompt_tokens < 0 or completion_tokens < 0:
        raise ValueError("Token counts must be non-negative")
    if cached_prompt_tokens > prompt_tokens:
        raise ValueError("cached_prompt_tokens cannot exceed prompt_tokens")
    rate = MODEL_RATES[model]
    # Bug in v0.1.0: bills full prompt_tokens AND cached_prompt_tokens separately
    prompt_usd = (prompt_tokens / 1_000_000.0) * rate.prompt_per_1m
    cached_usd = (cached_prompt_tokens / 1_000_000.0) * rate.cached_prompt_per_1m
    completion_usd = (completion_tokens / 1_000_000.0) * rate.completion_per_1m
    return round(prompt_usd + cached_usd + completion_usd, 6)
