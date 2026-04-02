"""Unit tests for budget analyzer."""

import numpy as np
import pandas as pd
import pytest

from src.analysis.budget_analyzer import BudgetAnalyzer


@pytest.fixture
def sample_expenses() -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=100, freq="D")
    rng = np.random.default_rng(42)
    return pd.DataFrame({
        "date": rng.choice(dates, size=200),
        "category": rng.choice(["Food & Groceries", "Housing", "Entertainment", "Transportation"], size=200),
        "amount": rng.uniform(5, 500, size=200).round(2),
        "payment_method": rng.choice(["credit_card", "debit_card", "cash"], size=200),
        "is_recurring": rng.choice([True, False], size=200),
        "description": ["Test expense"] * 200,
    })


class TestBudgetAnalyzer:
    def test_monthly_summary(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses, monthly_budget=4500)
        result = analyzer.monthly_summary()
        assert "total_spent" in result.columns
        assert "variance" in result.columns
        assert "over_budget" in result.columns

    def test_category_breakdown(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.category_breakdown()
        assert "pct_of_total" in result.columns
        assert abs(result["pct_of_total"].sum() - 100) < 0.5

    def test_spending_trends(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.spending_trends()
        assert "pct_change" in result.columns
        assert "rolling_3m_avg" in result.columns

    def test_payment_method_analysis(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.payment_method_analysis()
        assert len(result) == 3

    def test_day_of_week_analysis(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.day_of_week_analysis()
        assert len(result) == 7

    def test_recurring_vs_discretionary(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.recurring_vs_discretionary()
        assert len(result) == 2

    def test_anomaly_detection(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.anomaly_detection(threshold=2.0)
        assert isinstance(result, pd.DataFrame)

    def test_sql_analysis(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.sql_analysis("SELECT category, COUNT(*) as cnt FROM expenses GROUP BY category")
        assert len(result) == 4
        assert "cnt" in result.columns

    def test_top_expenses(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses)
        result = analyzer.top_expenses(n=10)
        assert len(result) == 10
        assert result["amount"].is_monotonic_decreasing

    def test_savings_analysis(self, sample_expenses):
        analyzer = BudgetAnalyzer(sample_expenses, monthly_budget=4500)
        result = analyzer.savings_analysis()
        assert "savings_rate" in result
        assert "meets_goal" in result
