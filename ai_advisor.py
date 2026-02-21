"""OpenAI analysis layer for deterministic monthly summary output."""

from __future__ import annotations

import json
import os
from typing import Any


def build_prompt_payload(portfolio_summary: dict[str, Any], fund_rows: list[dict[str, Any]], warnings: list[str]) -> str:
    """Build a deterministic, structured prompt payload."""
    payload = {
        "portfolio_summary": portfolio_summary,
        "fund_rows": fund_rows,
        "warnings": warnings,
        "instructions": [
            "You are a disciplined SEBI-style portfolio advisor.",
            "Provide concise monthly review.",
            "Be deterministic, factual, and non-motivational.",
            "Return sections: Overall portfolio health, Risk analysis, Fund-wise action (Add/Hold/Reduce), SIP suggestions, One paragraph insight.",
        ],
    }
    return json.dumps(payload, indent=2)


def generate_ai_advice(prompt_payload: str, model: str = "gpt-4o-mini") -> str:
    """Call OpenAI API for final textual advice.

    Uses OPENAI_API_KEY from environment variables.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return (
            "AI analysis skipped: OPENAI_API_KEY not set. "
            "Set the key to receive structured advisor commentary."
        )

    try:
        from openai import OpenAI
    except ModuleNotFoundError:
        return "AI analysis skipped: openai package not installed in this environment."

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=model,
        temperature=0,
        input=[
            {
                "role": "system",
                "content": "You are a disciplined SEBI-style portfolio advisor."
            },
            {
                "role": "user",
                "content": prompt_payload,
            },
        ],
    )

    return response.output_text.strip()
