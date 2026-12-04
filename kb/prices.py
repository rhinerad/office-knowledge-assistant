"""Prices used for the cost-per-1,000-questions row. Checked on the sources below on 2026-12-04; update them if
they change. These are estimates, not quotes."""

PRICES_CHECKED = "2026-12-04"
# USD per million tokens, from https://platform.claude.com/docs/en/about-claude/pricing (standard API, no batch,
# no caching, prompts under 100,000 tokens).
CLOUD_PRICES = {
    "claude-sonnet-5-5": {"name": "Claude Sonnet 5.5", "input": 2.00, "output": 10.00},
    "claude-haiku-5-5": {"name": "Claude Haiku 5.5", "input": 0.10, "output": 0.50},
}
# Prompt caching multipliers on the base input price (same page): 5-minute write 1.25x, 1-hour write 2x, read 0.1x.
# Electricity: Tennessee average retail price, all sectors, 2024: 10.90 cents/kWh
# (https://www.eia.gov/electricity/state/tennessee/).
KWH_USD = 0.109
# Assumed draw of the rest of the PC (CPU, memory, drives, fans) while answering, on top of the measured GPU draw.
REST_OF_PC_WATTS = 80


def cloud_cost(model, in_tokens, out_tokens):
    p = CLOUD_PRICES.get(model)
    if not p:
        return 0.0
    return (in_tokens * p["input"] + out_tokens * p["output"]) / 1e6


def cost_from_usage(model, u):
    """List-price cost of one call from the usage block Claude reports (plain, cache-write and cache-read tokens)."""
    p = CLOUD_PRICES.get(model)
    if not p:
        return 0.0
    cc = u.get("cache_creation") or {}
    w1h = cc.get("ephemeral_1h_input_tokens", 0)
    w5m = cc.get("ephemeral_5m_input_tokens", u.get("cache_creation_input_tokens", 0) - w1h)
    return (u.get("input_tokens", 0) * p["input"] + w5m * p["input"] * 1.25 + w1h * p["input"] * 2.0 +
            u.get("cache_read_input_tokens", 0) * p["input"] * 0.1 + u.get("output_tokens", 0) * p["output"]) / 1e6


def local_cost_per_1000(mean_seconds, gpu_watts):
    """Electricity for 1,000 answers: (GPU watts + rest of PC) x time. Excludes the cost of the PC itself."""
    if gpu_watts is None:
        return None
    kwh = (gpu_watts + REST_OF_PC_WATTS) * mean_seconds * 1000 / 3.6e6
    return kwh * KWH_USD
