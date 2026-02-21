"""Rule-based advisor engine for monthly mutual fund reviews."""

from __future__ import annotations

import pandas as pd


def apply_decision_rules(fund_metrics: pd.DataFrame) -> pd.DataFrame:
    """Apply strict rule-based actions to each fund.

    Rules:
    - ACCUMULATION: monthly_change <= -6 and return positive => ADD MORE
    - UNDERPERFORMANCE: equity annualized return < 12% with >= 6 months holding => REVIEW / SWITCH
    - PROFIT BOOKING: return > 40 and allocation > 30 => PARTIAL PROFIT BOOKING
    - STABLE: otherwise HOLD
    """
    reviewed = fund_metrics.copy()

    actions: list[str] = []
    reasons: list[str] = []

    for _, row in reviewed.iterrows():
        if pd.notna(row.get("monthly_change_pct")) and row["monthly_change_pct"] <= -6 and row["return_pct"] > 0:
            actions.append("ADD MORE")
            reasons.append("Monthly NAV corrected >6% while position remains profitable.")
        elif (
            bool(row.get("is_equity", False))
            and row.get("months_held", 0) >= 6
            and row.get("annualized_return_pct", 0) < 12
        ):
            actions.append("REVIEW / SWITCH")
            reasons.append("Under 12% annualized benchmark for 6+ months in equity category.")
        elif row["return_pct"] > 40 and row["allocation_pct"] > 30:
            actions.append("PARTIAL PROFIT BOOKING")
            reasons.append("High gain and high concentration in portfolio.")
        else:
            actions.append("HOLD")
            reasons.append("No rule trigger; continue disciplined monitoring.")

    reviewed["action"] = actions
    reviewed["reason"] = reasons
    return reviewed


def portfolio_level_warnings(fund_metrics: pd.DataFrame) -> list[str]:
    """Generate portfolio-level warnings from allocation rules."""
    small_cap_alloc = (
        fund_metrics.loc[fund_metrics["category"] == "Small Cap", "allocation_pct"].sum()
    )

    warnings: list[str] = []
    if small_cap_alloc > 35:
        warnings.append(
            f"High risk warning: Small Cap allocation is {small_cap_alloc:.2f}% (>35%)."
        )

    return warnings
