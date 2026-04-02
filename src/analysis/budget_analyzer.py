"""Budget analysis engine with SQL-style aggregations.

Provides monthly summaries, category breakdowns, trend analysis,
and budget adherence tracking using pandas and SQL queries.
"""

import numpy as np
import pandas as pd
import sqlite3
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BudgetAnalyzer:
    """Comprehensive budget and expense analysis."""

    def __init__(self, df: pd.DataFrame, monthly_budget: float = 4500):
        self.df = df.copy()
        self.monthly_budget = monthly_budget
        self._prepare_data()

    def _prepare_data(self) -> None:
        """Add derived time columns."""
        self.df["year"] = self.df["date"].dt.year
        self.df["month"] = self.df["date"].dt.month
        self.df["year_month"] = self.df["date"].dt.to_period("M").astype(str)
        self.df["day_of_week"] = self.df["date"].dt.day_name()
        self.df["week_number"] = self.df["date"].dt.isocalendar().week.astype(int)

    def monthly_summary(self) -> pd.DataFrame:
        """Monthly spending totals with budget comparison."""
        monthly = (
            self.df.groupby("year_month")["amount"]
            .agg(total_spent="sum", num_transactions="count", avg_transaction="mean")
            .reset_index()
        )
        monthly["budget"] = self.monthly_budget
        monthly["variance"] = self.monthly_budget - monthly["total_spent"]
        monthly["pct_of_budget"] = (monthly["total_spent"] / self.monthly_budget * 100).round(1)
        monthly["over_budget"] = monthly["variance"] < 0
        return monthly

    def category_breakdown(self) -> pd.DataFrame:
        """Spending breakdown by category."""
        breakdown = (
            self.df.groupby("category")["amount"]
            .agg(total="sum", count="count", mean="mean", median="median", std="std")
            .reset_index()
            .sort_values("total", ascending=False)
        )
        breakdown["pct_of_total"] = (breakdown["total"] / breakdown["total"].sum() * 100).round(1)
        return breakdown

    def monthly_category_pivot(self) -> pd.DataFrame:
        """Monthly spending pivot table by category."""
        return self.df.pivot_table(
            values="amount",
            index="year_month",
            columns="category",
            aggfunc="sum",
            fill_value=0,
        )

    def spending_trends(self) -> pd.DataFrame:
        """Month-over-month spending changes."""
        monthly = self.df.groupby("year_month")["amount"].sum().reset_index()
        monthly["pct_change"] = monthly["amount"].pct_change() * 100
        monthly["rolling_3m_avg"] = monthly["amount"].rolling(3).mean()
        return monthly

    def payment_method_analysis(self) -> pd.DataFrame:
        """Spending patterns by payment method."""
        return (
            self.df.groupby("payment_method")["amount"]
            .agg(total="sum", count="count", mean="mean")
            .reset_index()
            .sort_values("total", ascending=False)
        )

    def day_of_week_analysis(self) -> pd.DataFrame:
        """Spending patterns by day of week."""
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        result = (
            self.df.groupby("day_of_week")["amount"]
            .agg(total="sum", count="count", mean="mean")
            .reset_index()
        )
        result["day_of_week"] = pd.Categorical(result["day_of_week"], categories=day_order, ordered=True)
        return result.sort_values("day_of_week")

    def recurring_vs_discretionary(self) -> pd.DataFrame:
        """Compare recurring vs discretionary spending."""
        return (
            self.df.groupby("is_recurring")["amount"]
            .agg(total="sum", count="count", mean="mean")
            .reset_index()
            .replace({"is_recurring": {True: "Recurring", False: "Discretionary"}})
        )

    def anomaly_detection(self, threshold: float = 2.0) -> pd.DataFrame:
        """Flag unusually high expenses using z-score."""
        cat_mean = self.df.groupby("category")["amount"].transform("mean")
        cat_std = self.df.groupby("category")["amount"].transform("std").clip(lower=0.01)
        self.df["amount_zscore"] = (self.df["amount"] - cat_mean) / cat_std
        anomalies = self.df[self.df["amount_zscore"].abs() > threshold].copy()
        logger.info(f"Found {len(anomalies)} anomalous transactions (z > {threshold})")
        return anomalies[["date", "category", "amount", "description", "amount_zscore"]]

    def sql_analysis(self, query: str) -> pd.DataFrame:
        """Run SQL queries against the expense data using SQLite."""
        conn = sqlite3.connect(":memory:")
        self.df.to_sql("expenses", conn, index=False, if_exists="replace")
        result = pd.read_sql_query(query, conn)
        conn.close()
        return result

    def top_expenses(self, n: int = 20) -> pd.DataFrame:
        """Get the largest individual expenses."""
        return (
            self.df.nlargest(n, "amount")[["date", "category", "amount", "description", "payment_method"]]
            .reset_index(drop=True)
        )

    def savings_analysis(self, savings_goal_pct: float = 0.20) -> dict:
        """Calculate savings potential based on spending patterns."""
        total_income_estimate = self.monthly_budget * len(self.df["year_month"].unique())
        total_spent = self.df["amount"].sum()
        total_saved = total_income_estimate - total_spent
        savings_rate = total_saved / total_income_estimate if total_income_estimate > 0 else 0

        return {
            "total_income_estimate": round(total_income_estimate, 2),
            "total_spent": round(total_spent, 2),
            "total_saved": round(total_saved, 2),
            "savings_rate": round(savings_rate, 4),
            "savings_goal_pct": savings_goal_pct,
            "meets_goal": savings_rate >= savings_goal_pct,
            "monthly_avg_spent": round(total_spent / len(self.df["year_month"].unique()), 2),
        }
