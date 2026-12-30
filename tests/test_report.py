from __future__ import annotations

import copy
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from bill_analyzer.analysis import analyze
from bill_analyzer.demo import generate_demo_bill
from bill_analyzer.parser import read_bill
from bill_analyzer.report import render_report


class _TagCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.attrs: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        self.tags.append(tag)
        self.attrs.append(dict(attrs))


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        path = Path(cls._tmp.name) / "demo.xlsx"
        generate_demo_bill(path)
        frame = read_bill(path)
        cls.summary, cls.categorized = analyze(frame, generated_on="2026-12-30")
        cls.html = render_report(cls.summary, is_demo=True)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_report_has_expected_sections(self) -> None:
        for text in (
            "微信支付账单分析",
            "合成演示数据",
            "月度收支",
            "支出类别",
            "本期观察",
            "月度明细",
            "类别明细",
            "隐私说明",
        ):
            self.assertIn(text, self.html)
        self.assertIn(f"{self.summary['total_expense']:,.2f}", self.html)
        self.assertIn(self.summary["categories"][0]["category"], self.html)
        self.assertGreaterEqual(self.html.count("<svg"), 2)
        self.assertTrue(self.html.rstrip().endswith("</html>"))

    def test_report_is_parseable_html(self) -> None:
        parser = _TagCollector()
        parser.feed(self.html)
        self.assertIn("html", parser.tags)
        self.assertIn("body", parser.tags)
        self.assertGreaterEqual(parser.tags.count("table"), 2)
        self.assertGreaterEqual(parser.tags.count("svg"), 2)
        self.assertNotIn("script", parser.tags)
        self.assertNotIn("link", parser.tags)

    def test_report_has_no_raw_demo_fields(self) -> None:
        for raw_text in (
            "校园食堂",
            "生活超市",
            "城市地铁",
            "视频平台",
            "通信运营商",
            "线上书店",
            "校医院",
            "体育馆",
            "影城",
            "共享单车",
            "出行平台",
            "铁路购票平台",
            "快捷酒店",
            "兼职平台",
            "外卖平台",
            "校园奶茶店",
            "校外餐厅",
            "线上商城",
            "技能培训",
            "DEMO-",
            "储蓄卡",
        ):
            self.assertNotIn(raw_text, self.html)
        self.assertIn("交易单号、商户单号、支付方式、备注", self.html)

    def test_report_is_offline_and_self_contained(self) -> None:
        self.assertNotIn("https://", self.html)
        self.assertNotIn("<script", self.html)
        self.assertNotIn("<link", self.html)
        self.assertNotIn("@import", self.html)
        self.assertNotIn("url(", self.html)

    def test_non_demo_label(self) -> None:
        html = render_report(self.summary, is_demo=False)
        self.assertIn("本地生成 · 仅聚合统计", html)
        self.assertNotIn("合成演示数据", html)
        self.assertNotIn("合成演示", html)

    def test_title_and_dynamic_text_are_escaped(self) -> None:
        html = render_report(
            self.summary,
            is_demo=True,
            title="<script>alert(1)</script>",
        )
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

    def test_report_does_not_show_negative_zero_or_missing_values(self) -> None:
        summary = copy.deepcopy(self.summary)
        summary["categories"] = []
        summary["top_category"] = None
        html = render_report(summary, is_demo=True)
        self.assertIn("暂无类别", html)
        self.assertNotIn("NaN", html)
        self.assertNotIn("None", html)


if __name__ == "__main__":
    unittest.main()
