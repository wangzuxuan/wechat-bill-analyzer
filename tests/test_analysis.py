from __future__ import annotations

import json
import unittest

import pandas as pd

from bill_analyzer.analysis import analyze
from bill_analyzer.parser import COLUMNS


def sample_frame() -> pd.DataFrame:
    records = [
        ("2026-01-01 08:00:00", "转账", "家人", "生活费转账", "income", 500.0),
        ("2026-01-02 12:00:00", "商户消费", "校园食堂", "午餐", "expense", 30.0),
        ("2026-01-03 08:00:00", "商户消费", "校园食堂", "早餐", "expense", 20.0),
        ("2026-01-05 19:00:00", "商户消费", "生活超市", "日用百货", "expense", 100.0),
        ("2026-01-10 10:00:00", "零钱提现", "零钱提现", "/", "neutral", 200.0),
        ("2026-02-01 08:00:00", "转账", "家人", "生活费转账", "income", 300.0),
        ("2026-02-01 18:00:00", "商户消费", "城市地铁", "地铁票", "expense", 50.0),
    ]
    frame = pd.DataFrame(records, columns=list(COLUMNS))
    frame["timestamp"] = pd.to_datetime(frame["timestamp"])
    frame.attrs["skipped_rows"] = 0
    return frame


class AnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.summary, self.categorized = analyze(
            sample_frame(),
            generated_on="2026-12-30",
        )

    def test_totals_and_counts(self) -> None:
        self.assertEqual(self.summary["transaction_count"], 7)
        self.assertEqual(self.summary["expense_count"], 4)
        self.assertEqual(self.summary["income_count"], 2)
        self.assertEqual(self.summary["neutral_count"], 1)
        self.assertEqual(self.summary["total_expense"], 200.0)
        self.assertEqual(self.summary["total_income"], 800.0)
        self.assertEqual(self.summary["total_neutral"], 200.0)
        self.assertEqual(self.summary["net"], 600.0)
        self.assertEqual(self.summary["savings_rate"], 0.75)
        self.assertEqual(self.summary["month_count"], 2)
        self.assertEqual(self.summary["average_monthly_expense"], 100.0)
        self.assertEqual(self.summary["average_daily_expense"], 6.25)
        self.assertEqual(self.summary["date_start"], "2026-01-01")
        self.assertEqual(self.summary["date_end"], "2026-02-01")
        self.assertEqual(self.summary["uncategorized_count"], 0)
        self.assertEqual(self.summary["skipped_rows"], 0)

    def test_monthly_aggregation(self) -> None:
        monthly = {item["month"]: item for item in self.summary["monthly"]}
        self.assertEqual(list(monthly), ["2026-01", "2026-02"])
        january = monthly["2026-01"]
        self.assertEqual(january["expense"], 150.0)
        self.assertEqual(january["income"], 500.0)
        self.assertEqual(january["neutral"], 200.0)
        self.assertEqual(january["net"], 350.0)
        self.assertEqual(january["transaction_count"], 5)
        february = monthly["2026-02"]
        self.assertEqual(february["expense"], 50.0)
        self.assertEqual(february["income"], 300.0)
        self.assertEqual(february["net"], 250.0)
        self.assertEqual(february["transaction_count"], 2)
        self.assertEqual(self.summary["peak_expense_month"]["month"], "2026-01")

    def test_categories_only_cover_expenses(self) -> None:
        categories = {item["category"]: item for item in self.summary["categories"]}
        self.assertEqual(set(categories), {"日用购物", "餐饮美食", "交通出行"})
        self.assertEqual(categories["日用购物"]["amount"], 100.0)
        self.assertEqual(categories["餐饮美食"]["amount"], 50.0)
        self.assertEqual(categories["餐饮美食"]["transaction_count"], 2)
        self.assertEqual(categories["交通出行"]["amount"], 50.0)
        self.assertEqual(self.summary["top_category"]["category"], "日用购物")
        self.assertAlmostEqual(
            sum(item["share"] for item in self.summary["categories"]),
            1.0,
            places=5,
        )

    def test_income_and_neutral_get_fixed_labels(self) -> None:
        self.assertTrue((self.categorized.loc[self.categorized["direction"] == "income", "category"] == "收入").all())
        self.assertTrue(
            (self.categorized.loc[self.categorized["direction"] == "neutral", "category"] == "中性交易").all()
        )
        self.assertEqual(self.categorized["month"].tolist()[0], "2026-01")

    def test_summary_has_no_merchant_text(self) -> None:
        serialized = json.dumps(self.summary, ensure_ascii=False)
        for raw_text in ("校园食堂", "生活超市", "城市地铁", "日用百货", "地铁票"):
            self.assertNotIn(raw_text, serialized)
        self.assertNotIn("counterparty", self.summary)
        self.assertNotIn("product", self.summary)

    def test_empty_frame_is_rejected(self) -> None:
        empty = pd.DataFrame(columns=list(COLUMNS))
        with self.assertRaisesRegex(ValueError, "没有可解析"):
            analyze(empty)


if __name__ == "__main__":
    unittest.main()
