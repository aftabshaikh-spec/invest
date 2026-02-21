# Monthly Mutual Fund Review AI Agent

A monthly-run Python automation to review a manually tracked mutual fund portfolio.

## Input files
Place these CSV files in the project root:

1. `portfolio_transactions.csv`
   - `date` (YYYY-MM-DD)
   - `fund_name`
   - `units`
   - `nav_at_purchase`
   - `amount_invested`

2. `latest_nav.csv`
   - `fund_name`
   - `latest_nav`
   - `category` (`Large Cap`, `Mid Cap`, `Small Cap`, `Flexi Cap`, `Hybrid`, `Debt`)

Optional:

3. `last_month_nav.csv`
   - `fund_name`
   - `last_month_nav`

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set API key:

```bash
export OPENAI_API_KEY="your_key_here"
```

## Run
```bash
python main.py
```

This creates `monthly_report.txt`.
