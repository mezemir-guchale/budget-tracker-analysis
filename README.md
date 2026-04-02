# Expense & Budget Tracker Analysis

A data-driven personal finance analysis tool that processes expense records to provide monthly budgeting insights, spending pattern detection, anomaly flagging, and savings tracking. Features both pandas and SQL-based analytics.

## Problem Statement

Personal finance management requires understanding where money goes, identifying wasteful patterns, and tracking progress toward savings goals. This project analyzes expense data to provide actionable financial insights — the same analytical rigor applied to corporate audits, scaled down to personal budgets.

## Architecture

```
04-budget-tracker-analysis/
├── configs/              # Budget thresholds and categories
│   └── config.yaml
├── data/
│   ├── raw/              # Transaction records
│   └── processed/
├── reports/
│   └── figures/          # 6 analytical charts
├── scripts/
│   └── run_pipeline.py   # End-to-end analysis
├── src/
│   ├── analysis/         # Budget analyzer with SQL support
│   ├── data/             # Data generation and loading
│   ├── visualization/    # Matplotlib charts
│   └── utils/
└── tests/                # Unit tests
```

## Key Features

- **Monthly Budget Tracking**: Spending vs. budget with variance analysis
- **Category Breakdown**: Pie and bar chart analysis of spending distribution
- **SQL Analytics**: Run SQL queries against expense data (SQLite in-memory)
- **Anomaly Detection**: Z-score based flagging of unusual transactions
- **Trend Analysis**: Month-over-month changes with rolling averages
- **Savings Tracking**: Savings rate calculation and goal adherence
- **Recurring vs. Discretionary**: Split analysis for budget optimization

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| pandas | Data manipulation and aggregation |
| SQLite | SQL-based analytics |
| Matplotlib | Visualization |
| NumPy | Statistical calculations |

## Quick Start

```bash
git clone https://github.com/<username>/budget-tracker-analysis.git
cd budget-tracker-analysis
pip install -r requirements.txt && pip install -e .
python -m scripts.run_pipeline
pytest tests/ -v
```

## SQL Analytics Demo

```sql
SELECT category,
       COUNT(*) as txn_count,
       ROUND(SUM(amount), 2) as total,
       ROUND(AVG(amount), 2) as avg_amount
FROM expenses
GROUP BY category
ORDER BY total DESC
LIMIT 5
```

## Author

**Mezemir Neway Guchale**
- Email: gumezemir@gmail.com
- LinkedIn: [linkedin.com/in/mezemir-guchale](https://www.linkedin.com/in/mezemir-guchale)

## License

MIT
