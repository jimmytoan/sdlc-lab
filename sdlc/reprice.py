"""Report-time prices for GPT and Gemini runs.

The harness (`llm.py`) charges their cached input tokens at the full input price: a deliberate over-estimate, so that the
spend cap is safe. The records keep those figures. Reports re-price the recorded tokens here with cached tokens at the
cached price, so a report's costs are lower than `cost_usd` in the records. Claude runs were priced correctly and are
returned as recorded. Added 15 December 2026; reports before that showed the recorded figures.
"""
# USD per million tokens: uncached input, output, cached input. OpenAI list prices as read by browser-agents-lab and
# codex-practices-lab (November 2026); Gemini's cached price is from the LiteLLM price map.
PRICES = {
    "gpt-6.1-terra": (1.00, 5.00, 0.05),
    "gpt-6-luna": (0.10, 0.50, 0.01),
    "gemini-3.5-flash-lite": (0.30, 2.50, 0.03),
}


def cost(model, usage, recorded):
    """One call's or stage's usage at the cached price, or `recorded` for a model that needs no correction."""
    if model not in PRICES:
        return recorded
    i, o, r = PRICES[model]
    return (usage.get("input_tokens", 0) * i + usage.get("output_tokens", 0) * o
            + usage.get("cache_read_input_tokens", 0) * r) / 1e6


def run_cost(run):
    u = run["usage"]
    return sum(cost(run["model"], s, s["cost_usd"]) for s in u["stages"].values()) if run["model"] in PRICES else u["cost_usd"]
