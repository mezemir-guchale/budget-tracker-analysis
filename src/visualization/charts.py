"""Visualization module for budget and expense analysis."""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def plot_monthly_spending(monthly_df: pd.DataFrame, budget: float, save_path: str | None = None) -> None:
    """Plot monthly spending vs budget."""
    fig, ax = plt.subplots(figsize=(14, 5))

    colors = ["#dc2626" if over else "#2563eb" for over in monthly_df["over_budget"]]
    ax.bar(range(len(monthly_df)), monthly_df["total_spent"], color=colors, label="Spending")
    ax.axhline(y=budget, color="#f59e0b", linewidth=2, linestyle="--", label=f"Budget (${budget:,.0f})")

    ax.set_xticks(range(len(monthly_df)))
    ax.set_xticklabels(monthly_df["year_month"], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Amount ($)")
    ax.set_title("Monthly Spending vs Budget")
    ax.legend()
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        logger.info(f"Saved to {save_path}")
    plt.close(fig)


def plot_category_breakdown(breakdown_df: pd.DataFrame, save_path: str | None = None) -> None:
    """Plot spending by category — pie and bar chart."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Pie chart
    axes[0].pie(
        breakdown_df["total"], labels=breakdown_df["category"],
        autopct="%1.1f%%", startangle=90, pctdistance=0.85,
        textprops={"fontsize": 8},
    )
    axes[0].set_title("Spending Distribution by Category")

    # Horizontal bar
    axes[1].barh(breakdown_df["category"][::-1], breakdown_df["total"][::-1], color="#2563eb")
    axes[1].set_xlabel("Total Amount ($)")
    axes[1].set_title("Total Spending by Category")
    axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[1].grid(axis="x", alpha=0.3)

    fig.tight_layout()
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        logger.info(f"Saved to {save_path}")
    plt.close(fig)


def plot_spending_trends(trends_df: pd.DataFrame, save_path: str | None = None) -> None:
    """Plot spending trends with rolling average."""
    fig, ax = plt.subplots(figsize=(14, 5))

    ax.plot(range(len(trends_df)), trends_df["amount"], color="#2563eb",
            marker="o", markersize=4, label="Monthly Spending")
    if "rolling_3m_avg" in trends_df.columns:
        ax.plot(range(len(trends_df)), trends_df["rolling_3m_avg"], color="#dc2626",
                linewidth=2, linestyle="--", label="3-Month Rolling Avg")

    ax.set_xticks(range(len(trends_df)))
    ax.set_xticklabels(trends_df["year_month"], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Amount ($)")
    ax.set_title("Monthly Spending Trend")
    ax.legend()
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.grid(alpha=0.3)
    fig.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        logger.info(f"Saved to {save_path}")
    plt.close(fig)


def plot_payment_methods(payment_df: pd.DataFrame, save_path: str | None = None) -> None:
    """Plot spending by payment method."""
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ["#2563eb", "#dc2626", "#16a34a", "#f59e0b", "#7c3aed"]
    ax.bar(payment_df["payment_method"], payment_df["total"], color=colors[:len(payment_df)])
    ax.set_ylabel("Total Amount ($)")
    ax.set_title("Spending by Payment Method")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        logger.info(f"Saved to {save_path}")
    plt.close(fig)


def plot_day_of_week(dow_df: pd.DataFrame, save_path: str | None = None) -> None:
    """Plot spending patterns by day of week."""
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(dow_df["day_of_week"], dow_df["mean"], color="#2563eb")
    ax.set_ylabel("Average Transaction ($)")
    ax.set_title("Average Spending by Day of Week")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        logger.info(f"Saved to {save_path}")
    plt.close(fig)


def plot_recurring_vs_discretionary(rec_df: pd.DataFrame, save_path: str | None = None) -> None:
    """Plot recurring vs discretionary spending split."""
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(rec_df["total"], labels=rec_df["is_recurring"], autopct="%1.1f%%",
           colors=["#2563eb", "#f59e0b"], startangle=90, textprops={"fontsize": 12})
    ax.set_title("Recurring vs Discretionary Spending")
    fig.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        logger.info(f"Saved to {save_path}")
    plt.close(fig)
