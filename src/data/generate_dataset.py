"""Synthetic personal expense dataset generator.

Generates realistic household expense data with seasonal patterns,
recurring payments, and spending behavior variations.
"""

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)

CATEGORY_CONFIG = {
    "Housing": {"mean": 1200, "std": 50, "frequency": "monthly", "recurring": True},
    "Food & Groceries": {"mean": 45, "std": 25, "frequency": "weekly", "recurring": False},
    "Transportation": {"mean": 35, "std": 20, "frequency": "daily", "recurring": False},
    "Utilities": {"mean": 150, "std": 40, "frequency": "monthly", "recurring": True},
    "Healthcare": {"mean": 120, "std": 80, "frequency": "quarterly", "recurring": False},
    "Entertainment": {"mean": 30, "std": 25, "frequency": "weekly", "recurring": False},
    "Shopping": {"mean": 60, "std": 50, "frequency": "biweekly", "recurring": False},
    "Education": {"mean": 200, "std": 50, "frequency": "monthly", "recurring": True},
    "Insurance": {"mean": 350, "std": 20, "frequency": "monthly", "recurring": True},
    "Savings & Investments": {"mean": 500, "std": 100, "frequency": "monthly", "recurring": True},
    "Personal Care": {"mean": 25, "std": 15, "frequency": "biweekly", "recurring": False},
    "Miscellaneous": {"mean": 20, "std": 30, "frequency": "weekly", "recurring": False},
}

PAYMENT_METHODS = ["debit_card", "credit_card", "bank_transfer", "cash", "digital_wallet"]


def generate_expenses(
    n_records: int = 5000,
    start_date: str = "2023-01-01",
    end_date: str = "2024-12-31",
    random_state: int = 42,
) -> pd.DataFrame:
    """Generate synthetic expense records with realistic patterns."""
    rng = np.random.default_rng(random_state)
    dates = pd.date_range(start_date, end_date, freq="D")
    logger.info(f"Generating {n_records:,} expense records ({start_date} to {end_date})")

    records = []
    categories = list(CATEGORY_CONFIG.keys())
    category_weights = [0.05, 0.20, 0.15, 0.05, 0.03, 0.15, 0.10, 0.03, 0.02, 0.03, 0.08, 0.11]

    for _ in range(n_records):
        date = pd.Timestamp(rng.choice(dates))
        category = rng.choice(categories, p=category_weights)
        config = CATEGORY_CONFIG[category]

        # Seasonal adjustment
        month = date.month
        seasonal_factor = 1.0
        if category == "Entertainment" and month in [6, 7, 8, 12]:
            seasonal_factor = 1.4
        elif category == "Utilities" and month in [1, 2, 7, 8]:
            seasonal_factor = 1.3
        elif category == "Shopping" and month in [11, 12]:
            seasonal_factor = 1.8

        amount = max(0.50, rng.normal(config["mean"] * seasonal_factor, config["std"]))

        payment_method = rng.choice(PAYMENT_METHODS, p=[0.30, 0.35, 0.15, 0.10, 0.10])

        records.append({
            "date": date,
            "category": category,
            "amount": round(amount, 2),
            "payment_method": payment_method,
            "is_recurring": config["recurring"],
            "description": _generate_description(category, rng),
        })

    df = pd.DataFrame(records).sort_values("date").reset_index(drop=True)
    df["expense_id"] = [f"EXP-{i:05d}" for i in range(len(df))]

    logger.info(f"Generated {len(df):,} records, total: ${df['amount'].sum():,.2f}")
    return df


def _generate_description(category: str, rng: np.random.Generator) -> str:
    """Generate a realistic expense description."""
    descriptions = {
        "Housing": ["Rent payment", "Maintenance fee", "Property tax"],
        "Food & Groceries": ["Supermarket", "Farmers market", "Online grocery", "Bakery"],
        "Transportation": ["Gas station", "Public transit", "Rideshare", "Parking", "Car wash"],
        "Utilities": ["Electricity bill", "Water bill", "Internet", "Phone bill", "Gas bill"],
        "Healthcare": ["Pharmacy", "Doctor visit", "Lab test", "Dental", "Vision"],
        "Entertainment": ["Streaming service", "Movie tickets", "Concert", "Books", "Games"],
        "Shopping": ["Clothing", "Electronics", "Home decor", "Online order", "Gift"],
        "Education": ["Online course", "Books", "Tuition", "Certification"],
        "Insurance": ["Health insurance", "Car insurance", "Life insurance"],
        "Savings & Investments": ["Monthly savings", "Investment deposit", "Emergency fund"],
        "Personal Care": ["Haircut", "Gym membership", "Skincare", "Spa"],
        "Miscellaneous": ["ATM fee", "Subscription", "Donation", "Pet supplies", "Postage"],
    }
    return rng.choice(descriptions.get(category, ["Other"]))


if __name__ == "__main__":
    from src.utils.config import get_project_root
    df = generate_expenses()
    output_path = get_project_root() / "data" / "raw" / "expenses.csv"
    df.to_csv(output_path, index=False)
    logger.info(f"Saved to {output_path}")
