CREATE VIEW IF NOT EXISTS v_workstream_spend AS
SELECT
    workstream_id,
    COUNT(*) AS call_count,
    SUM(prompt_tokens) AS total_prompt_tokens,
    SUM(cached_prompt_tokens) AS total_cached_tokens,
    SUM(completion_tokens) AS total_completion_tokens,
    ROUND(SUM(cost_usd), 4) AS total_cost_usd
FROM telemetry_calls
GROUP BY workstream_id;

CREATE VIEW IF NOT EXISTS v_shadow_spend AS
SELECT
    call_id,
    model,
    prompt_tokens,
    completion_tokens,
    ROUND(cost_usd, 4) AS cost_usd
FROM telemetry_calls
WHERE workstream_id = '' OR cost_center = '';

CREATE VIEW IF NOT EXISTS v_model_mix AS
SELECT
    model,
    COUNT(*) AS call_count,
    ROUND(SUM(cost_usd), 4) AS total_cost_usd
FROM telemetry_calls
GROUP BY model;
