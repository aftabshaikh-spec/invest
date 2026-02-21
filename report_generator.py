"""Report rendering utilities."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from calculations import PortfolioSummary


def _format_fund_table(fund_df: pd.DataFrame) -> str:
    lines = ["Fund | Return % | Monthly Change % | Action | Reason"]
    lines.append("-" * 95)

    for _, row in fund_df.iterrows():
        monthly_change = (
            f"{row['monthly_change_pct']:.2f}" if pd.notna(row["monthly_change_pct"]) else "N/A"
        )
        lines.append(
            f"{row['fund_name']} | {row['return_pct']:.2f} | {monthly_change} | {row['action']} | {row['reason']}"
        )
    return "\n".join(lines)


def write_monthly_report(
    fund_df: pd.DataFrame,
    portfolio_summary: PortfolioSummary,
    warnings: list[str],
    ai_advice: str,
    output_path: str | Path = "monthly_report.txt",
) -> None:
    """Write final report in requested plain text format."""
    warning_text = "\n".join(f"- {w}" for w in warnings) if warnings else "- No portfolio-level warnings"

    report = f"""MONTHLY PORTFOLIO REPORT
Date: {date.today().isoformat()}

Overall Return: {portfolio_summary.total_return_pct:.2f}%
Risk Level: {portfolio_summary.risk_level}

Fund Analysis:
{_format_fund_table(fund_df)}

Portfolio Advice:
{warning_text}

AI Advisor Commentary:
{ai_advice}
"""
    Path(output_path).write_text(report, encoding="utf-8")
