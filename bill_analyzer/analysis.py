from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd

from .rules import apply_categories


def _round_money(value: float) -> float:
    return round(float(value), 2)


def analyze(frame: pd.DataFrame, categories=None, generated_on: str | None = None) -> tuple[dict[str, Any], pd.DataFrame]:
    """Build a JSON-serialisable aggregate summary and return the categorised rows."""
    if frame.empty:
        raise ValueError("账单中没有可解析的交易记录。")

    with_categories = apply_categories(frame, categories)
    with_categories["month"] = with_categories["timestamp"].dt.strftime("%Y-%m")
    with_categories = with_categories.sort_values("timestamp").reset_index(drop=True)

    direction_totals = with_categories.groupby("direction")["amount"].sum().to_dict()
    direction_counts = with_categories.groupby("direction")["amount"].size().to_dict()
    expense_total = float(direction_totals.get("expense", 0.0))
    income_total = float(direction_totals.get("income", 0.0))
    neutral_total = float(direction_totals.get("neutral", 0.0))
    net = income_total - expense_total

    month_pivot = (
        with_categories.pivot_table(index="month", columns="direction", values="amount", aggfunc="sum", fill_value=0.0)
        .reindex(columns=["expense", "income", "neutral"], fill_value=0.0)
    )
    month_counts = with_categories.groupby("month").size()
    monthly: list[dict[str, Any]] = []
    for month in sorted(with_categories["month"].unique()):
        expense = float(month_pivot.loc[month, "expense"])
        income = float(month_pivot.loc[month, "income"])
        neutral = float(month_pivot.loc[month, "neutral"])
        monthly.append(
            {
                "month": month,
                "expense": _round_money(expense),
                "income": _round_money(income),
                "neutral": _round_money(neutral),
                "net": _round_money(income - expense),
                "transaction_count": int(month_counts.get(month, 0)),
            }
        )

    expenses = with_categories[with_categories["direction"] == "expense"]
    category_frame = (
        expenses.groupby("category", as_index=False)
        .agg(amount=("amount", "sum"), transaction_count=("amount", "size"))
        .sort_values("amount", ascending=False)
    )
    category_items: list[dict[str, Any]] = []
    for _, row in category_frame.iterrows():
        amount = float(row["amount"])
        category_items.append(
            {
                "category": row["category"],
                "amount": _round_money(amount),
                "share": round(amount / expense_total, 6) if expense_total else 0.0,
                "transaction_count": int(row["transaction_count"]),
            }
        )

    dates = with_categories["timestamp"]
    start = dates.min().date()
    end = dates.max().date()
    days = max((end - start).days + 1, 1)
    peak = max(monthly, key=lambda item: item["expense"]) if monthly else None
    top_category = category_items[0] if category_items else None
    summary: dict[str, Any] = {
        "generated_on": generated_on or date.today().isoformat(),
        "transaction_count": int(len(with_categories)),
        "expense_count": int(direction_counts.get("expense", 0)),
        "income_count": int(direction_counts.get("income", 0)),
        "neutral_count": int(direction_counts.get("neutral", 0)),
        "total_expense": _round_money(expense_total),
        "total_income": _round_money(income_total),
        "net": _round_money(net),
        "total_neutral": _round_money(neutral_total),
        "savings_rate": round(net / income_total, 6) if income_total else None,
        "average_monthly_expense": _round_money(expense_total / len(monthly)) if monthly else 0.0,
        "average_daily_expense": _round_money(expense_total / days),
        "date_start": start.isoformat(),
        "date_end": end.isoformat(),
        "month_count": len(monthly),
        "monthly": monthly,
        "categories": category_items,
        "peak_expense_month": peak,
        "top_category": top_category,
        "uncategorized_count": int(sum(1 for c in with_categories["category"] if c == "其他")),
        "skipped_rows": int(frame.attrs.get("skipped_rows", 0)),
    }
    return summary, with_categories
