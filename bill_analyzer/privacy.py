from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

import pandas as pd


SAFE_COLUMNS = ["month", "direction", "category", "transaction_count", "amount_rounded"]


def round_money(value: float, step: int) -> float:
    """Round to a privacy-preserving bucket using half-up rounding."""
    if step < 1:
        raise ValueError("round_to 必须大于等于 1。")
    factor = Decimal(str(step))
    number = Decimal(str(value))
    return float((number / factor).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * factor)


def build_safe_aggregate(
    categorized: pd.DataFrame,
    *,
    round_to: int = 10,
    min_group_size: int = 3,
) -> pd.DataFrame:
    """Create a shareable aggregate without raw transaction rows or identifiers.

    Only month, direction, category, count, and a rounded amount are emitted.
    Category cells with fewer than ``min_group_size`` transactions in a month
    are merged into a generic bucket to reduce singling-out risk.
    """
    if min_group_size < 1:
        raise ValueError("min_group_size 必须大于等于 1。")
    work = categorized.copy()
    work["month"] = work["timestamp"].dt.strftime("%Y-%m")
    grouped = (
        work.groupby(["month", "direction", "category"], as_index=False)
        .agg(transaction_count=("amount", "size"), amount=("amount", "sum"))
    )
    rows: list[dict[str, object]] = []
    for (month, direction), part in grouped.groupby(["month", "direction"], sort=True):
        large = part[part["transaction_count"] >= min_group_size]
        small = part[part["transaction_count"] < min_group_size]
        for _, item in large.sort_values("category").iterrows():
            rows.append(
                {
                    "month": month,
                    "direction": direction,
                    "category": item["category"],
                    "transaction_count": int(item["transaction_count"]),
                    "amount_rounded": round_money(float(item["amount"]), round_to),
                }
            )
        if not small.empty:
            rows.append(
                {
                    "month": month,
                    "direction": direction,
                    "category": "其他（小组汇总）",
                    "transaction_count": int(small["transaction_count"].sum()),
                    "amount_rounded": round_money(float(small["amount"].sum()), round_to),
                }
            )
    output = pd.DataFrame(rows, columns=SAFE_COLUMNS)
    if not output.empty:
        output = output.sort_values(["month", "direction", "category"]).reset_index(drop=True)
    return output
