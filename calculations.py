"""Calculation engine for the Monthly Mutual Fund Review AI Agent."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Tuple

import pandas as pd

EQUITY_CATEGORIES = {"Large Cap", "Mid Cap", "Small Cap", "Flexi Cap"}


@dataclass
class PortfolioSummary:
    total_invested: float
    current_value: float
    total_return_pct: float
    category_allocation_pct: dict[str, float]
    risk_level: str


def _safe_div(numerator: float, denominator: float) -> float:
    """Return a safe division result in percentage terms when denominator is zero."""
    if denominator == 0:
        return 0.0
    return (numerator / denominator) * 100


def load_data(
    transactions_path: str | Path = "portfolio_transactions.csv",
    latest_nav_path: str | Path = "latest_nav.csv",
    last_month_nav_path: str | Path = "last_month_nav.csv",
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load required and optional input files.

    last_month_nav.csv is optional and expected to contain:
    fund_name,last_month_nav
    """
    tx = pd.read_csv(transactions_path, parse_dates=["date"])
    latest_nav = pd.read_csv(latest_nav_path)

    last_month_path = Path(last_month_nav_path)
    if last_month_path.exists():
        last_month_nav = pd.read_csv(last_month_nav_path)
    else:
        last_month_nav = pd.DataFrame(columns=["fund_name", "last_month_nav"])

    return tx, latest_nav, last_month_nav


def calculate_fund_metrics(
    transactions_df: pd.DataFrame,
    latest_nav_df: pd.DataFrame,
    last_month_nav_df: pd.DataFrame,
    as_of_date: date | None = None,
) -> pd.DataFrame:
    """Calculate all required fund-level metrics."""
    as_of_date = as_of_date or date.today()

    grouped = (
        transactions_df.groupby("fund_name", as_index=False)
        .agg(
            total_units=("units", "sum"),
            total_invested=("amount_invested", "sum"),
            first_investment_date=("date", "min"),
        )
        .copy()
    )

    merged = grouped.merge(latest_nav_df, on="fund_name", how="left")
    merged = merged.merge(last_month_nav_df, on="fund_name", how="left")

    merged["avg_cost_price"] = merged["total_invested"] / merged["total_units"].replace(0, pd.NA)
    merged["current_value"] = merged["total_units"] * merged["latest_nav"]
    merged["absolute_pl"] = merged["current_value"] - merged["total_invested"]
    merged["return_pct"] = (
        (merged["absolute_pl"] / merged["total_invested"].replace(0, pd.NA)) * 100
    )

    merged["monthly_change_pct"] = (
        (merged["latest_nav"] - merged["last_month_nav"])
        / merged["last_month_nav"].replace(0, pd.NA)
        * 100
    )

    merged["months_held"] = (
        (pd.Timestamp(as_of_date) - merged["first_investment_date"]) / pd.Timedelta(days=30)
    ).astype(float)

    total_portfolio_value = merged["current_value"].sum()
    merged["allocation_pct"] = merged["current_value"].apply(
        lambda x: _safe_div(x, total_portfolio_value)
    )

    merged["is_equity"] = merged["category"].isin(EQUITY_CATEGORIES)
    merged["annualized_return_pct"] = merged.apply(
        lambda row: (
            ((1 + (row["return_pct"] / 100)) ** (12 / row["months_held"]) - 1) * 100
            if row["months_held"] > 0 and row["total_invested"] > 0
            else 0.0
        ),
        axis=1,
    )

    return merged


def calculate_portfolio_summary(fund_metrics: pd.DataFrame) -> PortfolioSummary:
    """Calculate all required portfolio-level metrics."""
    total_invested = float(fund_metrics["total_invested"].sum())
    current_value = float(fund_metrics["current_value"].sum())
    total_return_pct = _safe_div(current_value - total_invested, total_invested)

    category_values = (
        fund_metrics.groupby("category", dropna=False)["current_value"].sum().to_dict()
    )
    category_allocation_pct = {
        category: _safe_div(value, current_value)
        for category, value in category_values.items()
    }

    small_mid_alloc = category_allocation_pct.get("Small Cap", 0) + category_allocation_pct.get(
        "Mid Cap", 0
    )
    if small_mid_alloc <= 25:
        risk_level = "Low"
    elif small_mid_alloc <= 45:
        risk_level = "Moderate"
    else:
        risk_level = "High"

    return PortfolioSummary(
        total_invested=total_invested,
        current_value=current_value,
        total_return_pct=total_return_pct,
        category_allocation_pct=category_allocation_pct,
        risk_level=risk_level,
    )
