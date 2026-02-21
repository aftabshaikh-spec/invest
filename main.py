"""Monthly Mutual Fund Review AI Agent.

Run monthly after updating:
- portfolio_transactions.csv
- latest_nav.csv
Optional:
- last_month_nav.csv (for monthly change %)
"""

from __future__ import annotations

from dataclasses import asdict

from ai_advisor import build_prompt_payload, generate_ai_advice
from calculations import calculate_fund_metrics, calculate_portfolio_summary, load_data
from decision_engine import apply_decision_rules, portfolio_level_warnings
from report_generator import write_monthly_report


def main() -> None:
    transactions_df, latest_nav_df, last_month_nav_df = load_data()

    fund_metrics = calculate_fund_metrics(transactions_df, latest_nav_df, last_month_nav_df)
    reviewed_funds = apply_decision_rules(fund_metrics)
    portfolio_summary = calculate_portfolio_summary(reviewed_funds)
    warnings = portfolio_level_warnings(reviewed_funds)

    prompt_payload = build_prompt_payload(
        portfolio_summary=asdict(portfolio_summary),
        fund_rows=reviewed_funds[
            [
                "fund_name",
                "category",
                "return_pct",
                "monthly_change_pct",
                "allocation_pct",
                "action",
                "reason",
            ]
        ].to_dict(orient="records"),
        warnings=warnings,
    )
    ai_advice = generate_ai_advice(prompt_payload)

    write_monthly_report(
        fund_df=reviewed_funds,
        portfolio_summary=portfolio_summary,
        warnings=warnings,
        ai_advice=ai_advice,
    )
    print("monthly_report.txt generated successfully.")


if __name__ == "__main__":
    main()
