from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook

from bill_analyzer.demo import FIRST_DATA_ROW, HEADER, HEADER_ROW, generate_demo_bill
from bill_analyzer.parser import BillFormatError, COLUMNS, read_bill


class DemoBillParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls._tmp.name) / "demo.xlsx"
        cls.info = generate_demo_bill(cls.path)
        cls.frame = read_bill(cls.path)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_demo_workbook_mimics_export_layout(self) -> None:
        workbook = load_workbook(self.path, read_only=False, data_only=True)
        sheet = workbook.active
        self.assertEqual(sheet.title, "Sheet1")
        self.assertIn("合成演示数据", str(sheet.cell(row=1, column=1).value))
        self.assertIn(f"共{self.info['transaction_count']}笔记录", str(sheet.cell(row=7, column=1).value))
        self.assertEqual(
            [sheet.cell(row=HEADER_ROW, column=column).value for column in range(1, len(HEADER) + 1)],
            list(HEADER),
        )
        self.assertIsInstance(sheet.cell(row=FIRST_DATA_ROW, column=1).value, datetime)
        self.assertEqual(sheet.cell(row=HEADER_ROW + 1, column=11).value, None)
        workbook.close()

    def test_reads_every_demo_row(self) -> None:
        self.assertEqual(len(self.frame), self.info["transaction_count"])
        self.assertEqual(self.frame.attrs["skipped_rows"], 0)
        self.assertTrue(self.frame.attrs["is_demo"])
        counts = self.frame["direction"].value_counts().to_dict()
        self.assertEqual(counts.get("expense"), self.info["expense_count"])
        self.assertEqual(counts.get("income"), self.info["income_count"])
        self.assertEqual(counts.get("neutral"), self.info["neutral_count"])

    def test_amounts_match_generator(self) -> None:
        for direction in ("expense", "income", "neutral"):
            amount = float(self.frame.loc[self.frame["direction"] == direction, "amount"].sum())
            self.assertAlmostEqual(round(amount, 2), self.info[f"total_{direction}"], places=2)
        self.assertTrue((self.frame["amount"] >= 0).all())

    def test_dates_match_generator_range(self) -> None:
        self.assertEqual(self.frame["timestamp"].min().date().isoformat(), self.info["date_start"])
        self.assertEqual(self.frame["timestamp"].max().date().isoformat(), self.info["date_end"])
        self.assertEqual(self.frame["timestamp"].dt.strftime("%Y-%m").nunique(), 12)

    def test_parser_keeps_only_analysis_fields(self) -> None:
        self.assertEqual(tuple(self.frame.columns), COLUMNS)
        for sensitive in ("交易单号", "商户单号", "支付方式", "当前状态", "备注"):
            self.assertNotIn(sensitive, self.frame.columns)

    def test_missing_required_column_raises(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.xlsx"
            workbook = Workbook()
            sheet = workbook.active
            sheet.append(["交易时间", "交易类型", "交易对方"])
            workbook.save(path)
            workbook.close()
            with self.assertRaisesRegex(BillFormatError, "缺少必要列"):
                read_bill(path)

    def test_unparseable_rows_are_counted_as_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "skips.xlsx"
            workbook = Workbook()
            sheet = workbook.active
            sheet.append(list(HEADER))
            sheet.append([datetime(2026, 1, 1), "商户消费", "校园食堂", "早餐", "支出", "invalid", "零钱", "支付成功", "DEMO-1", "DEMO-M1", ""])
            sheet.append([datetime(2026, 1, 2), "商户消费", "校园食堂", "午餐", "支出", 12.5, "零钱", "支付成功", "DEMO-2", "DEMO-M2", ""])
            workbook.save(path)
            workbook.close()
            frame = read_bill(path)
            self.assertEqual(len(frame), 1)
            self.assertEqual(frame.attrs["skipped_rows"], 1)
            self.assertEqual(frame.iloc[0]["amount"], 12.5)


if __name__ == "__main__":
    unittest.main()
