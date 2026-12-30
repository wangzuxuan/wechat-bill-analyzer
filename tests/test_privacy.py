from __future__ import annotations

import unittest

import pandas as pd

from bill_analyzer.parser import COLUMNS
from bill_analyzer.privacy import SAFE_COLUMNS, build_safe_aggregate, round_money
from bill_analyzer.rules import apply_categories


def categorized_frame() -> pd.DataFrame:
    records = [
        ("2026-01-02 12:00:00", "商户消费", "校园食堂", "午餐", "expense", 20.0),
        ("2026-01-03 12:00:00", "商户消费", "校园食堂", "午餐", "expense", 30.0),
        ("2026-01-04 08:00:00", "商户消费", "校园食堂", "早餐", "expense", 10.0),
        ("2026-01-05 08:00:00", "商户消费", "城市地铁", "地铁票", "expense", 5.0),
        ("2026-01-06 20:00:00", "商户消费", "线上商城", "换季服装", "expense", 100.0),
        ("2026-01-07 09:00:00", "转账", "家人", "生活费", "income", 500.0),
        ("2026-01-08 10:00:00", "零钱提现", "零钱提现", "/", "neutral", 200.0),
        ("2026-02-01 12:00:00", "商户消费", "校园食堂", "午餐", "expense", 15.0),
        ("2026-02-02 12:00:00", "商户消费", "校园食堂", "午餐", "expense", 25.0),
        ("2026-02-03 08:00:00", "商户消费", "校园食堂", "早餐", "expense", 5.0),
    ]
    frame = pd.DataFrame(records, columns=list(COLUMNS))
    frame["timestamp"] = pd.to_datetime(frame["timestamp"])
    return apply_categories(frame)


class PrivacyTests(unittest.TestCase):
    def test_safe_column_contract(self) -> None:
        self.assertEqual(
            SAFE_COLUMNS,
            ["month", "direction", "category", "transaction_count", "amount_rounded"],
        )

    def test_round_money_uses_half_up_buckets(self) -> None:
        self.assertEqual(round_money(105.0, 10), 110.0)
        self.assertEqual(round_money(104.99, 10), 100.0)
        self.assertEqual(round_money(9.5, 1), 10.0)
        with self.assertRaises(ValueError):
            round_money(10.0, 0)

    def test_small_groups_are_merged_per_month_and_direction(self) -> None:
        safe = build_safe_aggregate(categorized_frame(), round_to=10, min_group_size=3)
        self.assertEqual(list(safe.columns), SAFE_COLUMNS)
        january_expenses = safe[(safe["month"] == "2026-01") & (safe["direction"] == "expense")]
        by_category = {row["category"]: row for _, row in january_expenses.iterrows()}
        self.assertEqual(set(by_category), {"餐饮美食", "其他（小组汇总）"})
        self.assertEqual(by_category["餐饮美食"]["transaction_count"], 3)
        self.assertEqual(by_category["餐饮美食"]["amount_rounded"], 60.0)
        merged = by_category["其他（小组汇总）"]
        self.assertEqual(merged["transaction_count"], 2)
        # 5 + 100 = 105, round half-up to the nearest 10 => 110
        self.assertEqual(merged["amount_rounded"], 110.0)
        january_income = safe[(safe["month"] == "2026-01") & (safe["direction"] == "income")]
        self.assertEqual(january_income.iloc[0]["category"], "其他（小组汇总）")
        self.assertEqual(january_income.iloc[0]["transaction_count"], 1)

    def test_min_group_one_keeps_every_category(self) -> None:
        safe = build_safe_aggregate(categorized_frame(), round_to=10, min_group_size=1)
        january_expenses = safe[(safe["month"] == "2026-01") & (safe["direction"] == "expense")]
        self.assertEqual(
            set(january_expenses["category"]),
            {"餐饮美食", "交通出行", "日用购物"},
        )

    def test_amounts_are_rounded_to_step(self) -> None:
        safe = build_safe_aggregate(categorized_frame(), round_to=10, min_group_size=3)
        self.assertTrue((safe["amount_rounded"] % 10 == 0).all())
        self.assertTrue((safe["transaction_count"] > 0).all())

    def test_output_contains_no_raw_identifying_text(self) -> None:
        safe = build_safe_aggregate(categorized_frame(), round_to=10, min_group_size=3)
        serialized = safe.to_csv(index=False)
        for raw_text in ("校园食堂", "城市地铁", "线上商城", "家人", "生活费", "交易单号", "支付方式"):
            self.assertNotIn(raw_text, serialized)
        self.assertEqual(
            set(safe["direction"]),
            {"expense", "income", "neutral"},
        )
        self.assertTrue(safe["month"].str.match(r"^\d{4}-\d{2}$").all())

    def test_invalid_thresholds_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_safe_aggregate(categorized_frame(), round_to=10, min_group_size=0)


if __name__ == "__main__":
    unittest.main()
