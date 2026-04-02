"""End-to-end budget tracker analysis pipeline.

Usage:
    python -m scripts.run_pipeline
"""

from pathlib import Path

from src.analysis.budget_analyzer import BudgetAnalyzer
from src.data.generate_dataset import generate_expenses
from src.data.loader import load_expenses
from src.utils.config import load_config
from src.utils.logger import get_logger
from src.visualization.charts import (
    plot_category_breakdown,
    plot_day_of_week,
    plot_monthly_spending,
    plot_payment_methods,
    plot_recurring_vs_discretionary,
    plot_spending_trends,
)

logger = get_logger(__name__)


def main() -> None:
    config = load_config()

    # ── Step 1: Generate or load data ──
    raw_path = Path(config["data"]["raw_path"])
    if not raw_path.exists():
        logger.info("Generating synthetic expense data")
        df = generate_expenses(
            n_records=config["data"]["n_records"],
            start_date=config["data"]["date_range"]["start"],
            end_date=config["data"]["date_range"]["end"],
            random_state=config["data"]["random_state"],
        )
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(raw_path, index=False)
    else:
        df = load_expenses(raw_path)

    # ── Step 2: Analyze ──
    budget = config["analysis"]["monthly_budget"]
    analyzer = BudgetAnalyzer(df, monthly_budget=budget)

    monthly = analyzer.monthly_summary()
    categories = analyzer.category_breakdown()
    trends = analyzer.spending_trends()
    payments = analyzer.payment_method_analysis()
    dow = analyzer.day_of_week_analysis()
    recurring = analyzer.recurring_vs_discretionary()
    anomalies = analyzer.anomaly_detection()
    top = analyzer.top_expenses()
    savings = analyzer.savings_analysis(config["analysis"]["savings_goal_pct"])

    # SQL demo
    sql_result = analyzer.sql_analysis("""
        SELECT category,
               COUNT(*) as txn_count,
               ROUND(SUM(amount), 2) as total,
               ROUND(AVG(amount), 2) as avg_amount
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
        LIMIT 5
    """)

    # ── Step 3: Print insights ──
    print("\n" + "=" * 60)
    print("BUDGET ANALYSIS REPORT")
    print("=" * 60)

    print(f"\nSavings Analysis:")
    for k, v in savings.items():
        print(f"  {k}: {v}")

    print(f"\nTop 5 Categories (SQL Query):")
    print(sql_result.to_string(index=False))

    print(f"\nAnomalous Transactions: {len(anomalies)}")
    if len(anomalies) > 0:
        print(anomalies.head(10).to_string(index=False))

    over_budget_months = monthly[monthly["over_budget"]]
    print(f"\nMonths Over Budget: {len(over_budget_months)}/{len(monthly)}")

    # ── Step 4: Generate visualizations ──
    figures_dir = Path(config["paths"]["figures"])
    plot_monthly_spending(monthly, budget, str(figures_dir / "monthly_spending.png"))
    plot_category_breakdown(categories, str(figures_dir / "category_breakdown.png"))
    plot_spending_trends(trends, str(figures_dir / "spending_trends.png"))
    plot_payment_methods(payments, str(figures_dir / "payment_methods.png"))
    plot_day_of_week(dow, str(figures_dir / "day_of_week.png"))
    plot_recurring_vs_discretionary(recurring, str(figures_dir / "recurring_vs_discretionary.png"))

    logger.info("Pipeline complete")


if __name__ == "__main__":
    main()
