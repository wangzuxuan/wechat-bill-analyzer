from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from bill_analyzer.demo import generate_demo_bill
from bill_analyzer.privacy import SAFE_COLUMNS


ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.directory = Path(cls._tmp.name)
        cls.bill = cls.directory / "demo.xlsx"
        cls.info = generate_demo_bill(cls.bill)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
        return subprocess.run(
            [sys.executable, "-m", "bill_analyzer", *args],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            timeout=120,
        )

    def test_analyze_writes_report_and_summary_without_merchant_names(self) -> None:
        report = self.directory / "report.html"
        summary_json = self.directory / "summary.json"
        result = self._run(
            "analyze",
            "--input", str(self.bill),
            "--report", str(report),
            "--summary-json", str(summary_json),
            "--demo",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(report.is_file())
        self.assertTrue(summary_json.is_file())
        self.assertIn("合成演示数据", report.read_text(encoding="utf-8"))
        summary = json.loads(summary_json.read_text(encoding="utf-8"))
        self.assertTrue(summary["is_demo"])
        self.assertEqual(summary["transaction_count"], self.info["transaction_count"])
        for raw_text in ("校园食堂", "生活超市", "交易单号"):
            self.assertNotIn(raw_text, result.stdout)
            self.assertNotIn(raw_text, result.stderr)
        self.assertNotIn("校园食堂", report.read_text(encoding="utf-8"))

    def test_export_safe_writes_only_aggregate_columns(self) -> None:
        output = self.directory / "safe.csv"
        result = self._run(
            "export-safe",
            "--input", str(self.bill),
            "--output", str(output),
            "--round-to", "10",
            "--min-group", "3",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(output.is_file())
        frame = pd.read_csv(output)
        self.assertEqual(list(frame.columns), SAFE_COLUMNS)
        self.assertTrue((frame["amount_rounded"] % 10 == 0).all())
        serialized = output.read_text(encoding="utf-8-sig")
        for raw_text in ("校园食堂", "城市地铁", "DEMO-", "储蓄卡"):
            self.assertNotIn(raw_text, serialized)
        self.assertIn("月份 + 类别 + 金额", result.stdout)

    def test_demo_marker_is_detected_without_flag(self) -> None:
        report = self.directory / "auto_report.html"
        summary_json = self.directory / "auto_summary.json"
        result = self._run(
            "analyze",
            "--input", str(self.bill),
            "--report", str(report),
            "--summary-json", str(summary_json),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("合成演示数据", report.read_text(encoding="utf-8"))
        self.assertTrue(json.loads(summary_json.read_text(encoding="utf-8"))["is_demo"])

    def test_demo_flag_rejects_file_without_demo_marker(self) -> None:
        unmarked = self.directory / "not_demo.xlsx"
        workbook = load_workbook(self.bill)
        workbook.active["A1"] = "微信支付账单明细"
        workbook.save(unmarked)
        workbook.close()
        report = self.directory / "refused_report.html"
        result = self._run(
            "analyze",
            "--input", str(unmarked),
            "--report", str(report),
            "--demo",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("合成演示数据", result.stderr)
        self.assertFalse(report.exists())

    def test_invalid_threshold_returns_usage_error(self) -> None:
        output = self.directory / "safe.csv"
        result = self._run(
            "export-safe",
            "--input", str(self.bill),
            "--output", str(output),
            "--round-to", "0",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("必须为正整数", result.stderr)


if __name__ == "__main__":
    unittest.main()
