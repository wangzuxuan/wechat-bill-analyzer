from __future__ import annotations

import html
import math
from typing import Any

from . import __version__


_CSS = r"""
:root {
  --paper: #f3ede1;
  --paper-deep: #e7dcc8;
  --card: #fffdf8;
  --ink: #1b2a25;
  --ink-soft: #46564f;
  --muted: #7b857d;
  --line: rgba(27, 42, 37, 0.12);
  --teal: #0f5b52;
  --teal-bright: #1f7a6c;
  --jade: #2d7c6f;
  --coral: #cf6248;
  --amber: #c98a2e;
  --shadow: 0 18px 50px rgba(53, 40, 20, 0.06);
  --serif: "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", "SimSun", Georgia, serif;
  --sans: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Helvetica Neue", Arial, sans-serif;
}

* { box-sizing: border-box; }

html { scroll-behavior: smooth; }

body {
  margin: 0;
  color: var(--ink);
  background:
    radial-gradient(circle at 8% 4%, rgba(207, 98, 72, 0.10), transparent 32rem),
    radial-gradient(circle at 92% 0%, rgba(15, 91, 82, 0.13), transparent 38rem),
    var(--paper);
  font-family: var(--sans);
  font-size: 15px;
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}

.page {
  width: min(1120px, calc(100% - 40px));
  margin: 0 auto;
  padding: 26px 0 54px;
}

.hero {
  position: relative;
  padding: 30px 0 34px;
  border-bottom: 1px solid var(--line);
}

.hero-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
  margin-bottom: 34px;
}

.eyebrow {
  margin: 0;
  color: var(--teal);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.2em;
  text-transform: uppercase;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  font-size: 11px;
  letter-spacing: 0.08em;
}

.brand-mark {
  width: 26px;
  height: 26px;
  border-radius: 8px;
  background: var(--teal);
  color: #fff8e9;
  display: inline-grid;
  place-items: center;
  font-family: var(--serif);
  font-size: 15px;
  font-weight: 700;
  line-height: 1;
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 12px;
  border-radius: 999px;
  border: 1px solid transparent;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.03em;
  white-space: nowrap;
}

.badge::before {
  content: "";
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
  opacity: 0.8;
}

.badge.demo {
  color: #6c480d;
  background: #f5e2b8;
  border-color: #e7c98d;
}

.badge.local {
  color: var(--teal);
  background: rgba(15, 91, 82, 0.08);
  border-color: rgba(15, 91, 82, 0.18);
}

h1 {
  max-width: 850px;
  margin: 0;
  font-family: var(--serif);
  font-size: clamp(42px, 6.2vw, 70px);
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: -0.03em;
}

.lede {
  max-width: 680px;
  margin: 20px 0 0;
  color: var(--ink-soft);
  font-size: 16px;
  line-height: 1.8;
}

.meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 14px 40px;
  margin: 30px 0 0;
}

.meta-row div {
  min-width: 120px;
}

.meta-row dt {
  margin: 0 0 3px;
  color: var(--muted);
  font-size: 11px;
  letter-spacing: 0.1em;
}

.meta-row dd {
  margin: 0;
  font-family: var(--serif);
  font-size: 17px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.hero-rule {
  width: 62px;
  height: 4px;
  margin-top: 32px;
  border-radius: 99px;
  background: var(--coral);
}

.metrics {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14px;
  margin: 28px 0 32px;
}

.metric {
  position: relative;
  overflow: hidden;
  padding: 19px 18px 17px 21px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: var(--card);
  box-shadow: 0 12px 30px rgba(53, 40, 20, 0.05);
}

.metric::before {
  content: "";
  position: absolute;
  inset: 0 auto 0 0;
  width: 3px;
  background: var(--accent, var(--teal));
}

.metric .label {
  margin: 0;
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.metric .value {
  margin-top: 9px;
  font-family: var(--serif);
  font-size: clamp(24px, 2.4vw, 31px);
  font-weight: 700;
  line-height: 1.15;
  letter-spacing: -0.025em;
  font-variant-numeric: tabular-nums;
  word-break: break-all;
}

.metric .note {
  margin-top: 9px;
  color: var(--muted);
  font-size: 11.5px;
  line-height: 1.5;
}

.metric.dark {
  border-color: transparent;
  background: var(--teal);
  color: #fbf5e8;
  box-shadow: 0 18px 46px rgba(15, 91, 82, 0.22);
}

.metric.dark .label,
.metric.dark .note { color: rgba(251, 245, 232, 0.72); }

.metric.dark .value.negative { color: #ffd4c6; }

.metric .value.negative,
td.negative { color: var(--coral); }

td.positive { color: var(--jade); }

.panel {
  margin-bottom: 20px;
  padding: 28px;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: var(--card);
  box-shadow: var(--shadow);
}

.section-head {
  display: flex;
  gap: 15px;
  align-items: flex-start;
  margin-bottom: 20px;
}

.section-no {
  min-width: 30px;
  padding-top: 6px;
  border-top: 2px solid var(--coral);
  color: var(--coral);
  font-family: var(--serif);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  line-height: 1.2;
}

h2 {
  margin: 0;
  font-family: var(--serif);
  font-size: 25px;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.015em;
}

.section-head p,
.section-sub {
  margin: 4px 0 0;
  color: var(--muted);
  font-size: 12.5px;
}

.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  margin: 0 0 4px;
  color: var(--muted);
  font-size: 12px;
}

.legend span {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.legend i {
  width: 10px;
  height: 10px;
  border-radius: 3px;
}

.legend .expense { background: var(--coral); }
.legend .income { background: var(--teal-bright); }

.chart-scroll {
  overflow-x: auto;
  padding: 4px 0 0;
}

svg.chart {
  display: block;
  width: 100%;
  min-width: 760px;
  height: auto;
  overflow: visible;
  font-family: var(--sans);
}

.axis-text {
  fill: var(--muted);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}

.axis-label {
  fill: var(--ink-soft);
  font-size: 12px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.grid-line {
  stroke: rgba(27, 42, 37, 0.09);
  stroke-width: 1;
}

.baseline {
  stroke: rgba(27, 42, 37, 0.22);
  stroke-width: 1.2;
}

.bar {
  transition: opacity 0.16s ease;
}

.month-group:hover .bar { opacity: 0.72; }

.bar-expense { fill: var(--coral); }
.bar-income { fill: var(--teal-bright); }

.cat-label {
  fill: var(--ink);
  font-size: 13.5px;
  font-weight: 600;
}

.cat-track { fill: #f0e8d9; }

.cat-amount {
  fill: var(--ink-soft);
  font-size: 13px;
  font-variant-numeric: tabular-nums;
}

.cat-share {
  fill: var(--muted);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}

.cat-bar.c0 { fill: var(--teal); }
.cat-bar.c1 { fill: var(--amber); }
.cat-bar.c2 { fill: var(--coral); }
.cat-bar.c3 { fill: #668a73; }
.cat-bar.c4 { fill: #a56a37; }

.chart-note {
  margin: 12px 0 0;
  color: var(--muted);
  font-size: 12px;
}

.obs-section {
  margin: 26px 0 22px;
}

.observations {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.observation {
  padding: 21px 22px;
  border: 1px solid var(--line);
  border-radius: 20px;
  background: linear-gradient(145deg, rgba(255, 253, 248, 0.98), rgba(245, 238, 224, 0.9));
}

.observation .tag {
  margin: 0;
  color: var(--teal);
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.14em;
}

.observation .headline {
  margin: 7px 0 6px;
  font-family: var(--serif);
  font-size: 24px;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.015em;
}

.observation p:last-child {
  margin: 0;
  color: var(--ink-soft);
  font-size: 12.5px;
  line-height: 1.75;
}

.observation strong {
  color: var(--ink);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.table-wrap {
  overflow-x: auto;
  border: 1px solid var(--line);
  border-radius: 15px;
}

table {
  width: 100%;
  min-width: 620px;
  border-collapse: collapse;
  font-size: 13px;
  font-variant-numeric: tabular-nums;
}

th {
  padding: 12px 15px;
  background: rgba(15, 91, 82, 0.06);
  color: var(--teal);
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-align: right;
  white-space: nowrap;
}

th:first-child,
td:first-child { text-align: left; }

td {
  padding: 11px 15px;
  border-top: 1px solid var(--line);
  color: var(--ink-soft);
  text-align: right;
  white-space: nowrap;
}

tbody tr:hover { background: rgba(255, 255, 255, 0.62); }

tfoot td {
  border-top: 1px solid rgba(15, 91, 82, 0.2);
  background: rgba(15, 91, 82, 0.04);
  color: var(--ink);
  font-weight: 700;
}

.month-cell {
  color: var(--ink);
  font-weight: 600;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.rank {
  width: 50px;
  color: var(--muted);
}

.privacy {
  margin-top: 34px;
  padding: 26px 28px;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: rgba(27, 42, 37, 0.04);
}

.privacy h2 {
  margin-bottom: 10px;
  font-size: 19px;
}

.privacy p {
  margin: 0 0 8px;
  color: var(--ink-soft);
  font-size: 12.5px;
  line-height: 1.8;
}

.footer-meta {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px 18px;
  margin-top: 18px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 11px;
  letter-spacing: 0.02em;
}

@media (max-width: 920px) {
  .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .metric.dark { grid-column: span 2; }
  .observations { grid-template-columns: 1fr; }
  .panel { padding: 23px; }
}

@media (max-width: 600px) {
  .page { width: min(100% - 26px, 1120px); padding-top: 12px; }
  .hero-top { align-items: flex-start; flex-direction: column; gap: 18px; margin-bottom: 28px; }
  .metrics { grid-template-columns: 1fr; }
  .metric.dark { grid-column: auto; }
  .panel { padding: 19px 16px; border-radius: 20px; }
  .observation { padding: 18px; }
  .privacy { padding: 22px 19px; }
  .meta-row { gap: 12px 22px; }
  .lede { font-size: 14.5px; }
}

@media print {
  @page { margin: 16mm; }
  body { background: #fff; }
  .page { width: 100%; padding: 0; }
  .panel,
  .metric,
  .observation { box-shadow: none; break-inside: avoid; }
  .chart-scroll,
  .table-wrap { overflow: visible; }
  svg.chart { min-width: 0; }
  .hero { padding-top: 0; }
}
"""


def _escape(value: Any) -> str:
    return html.escape(str(value if value is not None else ""))


def _money(value: Any) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = 0.0
    sign = "-" if number < 0 else ""
    return f"{sign}¥{abs(number):,.2f}"


def _percent(value: Any) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = 0.0
    return f"{number * 100:.1f}%"


def _human_month(value: Any) -> str:
    text = str(value or "")
    try:
        year, month = text.split("-", 1)
        return f"{int(year)} 年 {int(month)} 月"
    except (TypeError, ValueError):
        return _escape(text or "—")


def _nice_axis_max(value: float, intervals: int = 5) -> float:
    if value <= 0:
        return float(intervals)
    raw = value / intervals
    magnitude = 10 ** math.floor(math.log10(raw))
    step = magnitude * 10
    for factor in (1, 2, 2.5, 5, 10):
        candidate = factor * magnitude
        if candidate >= raw - 1e-9:
            step = candidate
            break
    return step * intervals


def _axis_number(value: float, maximum: float) -> str:
    if maximum >= 100:
        text = f"{value:,.0f}"
    elif maximum >= 10:
        text = f"{value:,.1f}"
    else:
        text = f"{value:,.2f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return f"¥{text}"


def _monthly_chart(summary: dict[str, Any]) -> str:
    monthly = summary.get("monthly") or []
    if not monthly:
        return '<p class="chart-note">暂无月度数据。</p>'

    width, height = 1000, 352
    left, right, top, bottom = 76, 16, 20, 50
    plot_width = width - left - right
    plot_height = height - top - bottom
    baseline = top + plot_height

    max_value = max(
        max(float(item.get("expense", 0)), float(item.get("income", 0)))
        for item in monthly
    )
    intervals = 5
    axis_max = _nice_axis_max(max_value, intervals)
    parts: list[str] = [
        f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="月度收支柱状图，共 {len(monthly)} 个月" xmlns="http://www.w3.org/2000/svg">'
    ]

    for index in range(intervals + 1):
        value = axis_max * index / intervals
        y = baseline - (value / axis_max) * plot_height
        parts.append(
            f'<line class="{"baseline" if index == 0 else "grid-line"}" '
            f'x1="{left}" y1="{y:.2f}" x2="{left + plot_width}" y2="{y:.2f}"/>'
        )
        parts.append(
            f'<text class="axis-text" x="{left - 11}" y="{y + 4:.2f}" '
            f'text-anchor="end">{_escape(_axis_number(value, axis_max))}</text>'
        )

    slot = plot_width / len(monthly)
    bar_width = min(23.0, max(7.0, slot * 0.31))
    gap = min(5.0, max(2.0, slot * 0.07))

    for index, item in enumerate(monthly):
        expense = float(item.get("expense", 0))
        income = float(item.get("income", 0))
        center = left + slot * (index + 0.5)
        expense_x = center - bar_width - gap / 2
        income_x = center + gap / 2
        expense_height = (expense / axis_max) * plot_height
        income_height = (income / axis_max) * plot_height
        month = str(item.get("month", ""))
        label = f"{month[2:4]}/{month[5:7]}" if len(month) == 7 else month
        tooltip = (
            f"{month}｜支出 {_money(expense)}｜收入 {_money(income)}"
            f"｜净结余 {_money(float(item.get('net', 0)))}"
        )
        parts.append(f'<g class="month-group"><title>{_escape(tooltip)}</title>')
        parts.append(
            f'<rect x="{expense_x:.2f}" y="{baseline - expense_height:.2f}" '
            f'width="{bar_width:.2f}" height="{expense_height:.2f}" rx="3" class="bar bar-expense"/>'
        )
        parts.append(
            f'<rect x="{income_x:.2f}" y="{baseline - income_height:.2f}" '
            f'width="{bar_width:.2f}" height="{income_height:.2f}" rx="3" class="bar bar-income"/>'
        )
        parts.append(
            f'<text class="axis-label" x="{center:.2f}" y="{baseline + 27}" '
            f'text-anchor="middle">{_escape(label)}</text>'
        )
        parts.append("</g>")

    parts.append("</svg>")
    return "".join(parts)


def _category_chart(summary: dict[str, Any]) -> str:
    categories = summary.get("categories") or []
    if not categories:
        return '<p class="chart-note">本期没有支出类别数据。</p>'

    width = 1000
    row_height = 46
    top = 8
    height = top + row_height * len(categories) + 6
    label_width = 142
    bar_x = 150
    track_width = 560
    amount_x = 842
    share_x = 978
    max_amount = max(float(item.get("amount", 0)) for item in categories) or 1.0

    parts: list[str] = [
        f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="支出类别横向柱状图，共 {len(categories)} 个类别" '
        f'xmlns="http://www.w3.org/2000/svg">'
    ]
    bar_y_offset = 13
    for index, item in enumerate(categories):
        baseline = top + row_height * index + 27
        amount = float(item.get("amount", 0))
        bar_width = (amount / max_amount) * track_width if amount > 0 else 0
        bar_width = max(bar_width, 4.0) if amount > 0 else 0
        category = _escape(item.get("category", ""))
        color_class = f"c{index % 5}"
        tooltip = (
            f"{category}｜支出 {_money(amount)}｜占比 {_percent(item.get('share'))}"
            f"｜{int(item.get('transaction_count', 0))} 笔"
        )
        parts.append(f'<g class="category-group"><title>{_escape(tooltip)}</title>')
        parts.append(
            f'<text class="cat-label" x="0" y="{baseline}" text-anchor="start">{category}</text>'
        )
        parts.append(
            f'<rect class="cat-track" x="{bar_x}" y="{baseline - bar_y_offset}" '
            f'width="{track_width}" height="15" rx="7.5"/>'
        )
        if bar_width > 0:
            parts.append(
                f'<rect class="cat-bar {color_class}" x="{bar_x}" y="{baseline - bar_y_offset}" '
                f'width="{bar_width:.2f}" height="15" rx="7.5"/>'
            )
        parts.append(
            f'<text class="cat-amount" x="{amount_x}" y="{baseline}" '
            f'text-anchor="end">{_escape(_money(amount))}</text>'
        )
        parts.append(
            f'<text class="cat-share" x="{share_x}" y="{baseline}" '
            f'text-anchor="end">{_escape(_percent(item.get("share")))}</text>'
        )
        parts.append("</g>")
    parts.append("</svg>")
    return "".join(parts)


def _section_head(number: str, title: str, subtitle: str) -> str:
    return (
        '<div class="section-head">'
        f'<span class="section-no">{_escape(number)}</span>'
        f'<div><h2>{_escape(title)}</h2><p>{_escape(subtitle)}</p></div>'
        "</div>"
    )


def _metric(
    label: str,
    value: str,
    note: str | list[str] | tuple[str, ...],
    *,
    accent: str = "var(--teal)",
    dark: bool = False,
    value_class: str = "",
) -> str:
    classes = "metric dark" if dark else "metric"
    if isinstance(note, (list, tuple)):
        note_html = "<br>".join(_escape(item) for item in note)
    else:
        note_html = _escape(note)
    return (
        f'<article class="{classes}" style="--accent:{accent}">'
        f'<p class="label">{_escape(label)}</p>'
        f'<div class="value {value_class}">{_escape(value)}</div>'
        f'<div class="note">{note_html}</div>'
        "</article>"
    )


def _observations(summary: dict[str, Any]) -> str:
    peak = summary.get("peak_expense_month") or {}
    if float(peak.get("expense", 0) or 0) > 0:
        peak_headline = _human_month(peak.get("month"))
        peak_body = (
            f"当月支出 <strong>{_money(peak.get('expense'))}</strong>，"
            f"收入 {_money(peak.get('income'))}，"
            f"净结余 {_money(peak.get('net'))}。"
        )
    else:
        peak_headline = "暂无支出"
        peak_body = "账单中没有支出记录。"

    top = summary.get("top_category") or {}
    if top and top.get("category"):
        top_headline = _escape(top.get("category"))
        top_body = (
            f"合计支出 <strong>{_money(top.get('amount'))}</strong>，"
            f"占总支出的 {_percent(top.get('share'))}，"
            f"共 {int(top.get('transaction_count', 0)):,} 笔。"
        )
    else:
        top_headline = "暂无类别"
        top_body = "账单中没有可归类的支出记录。"

    uncategorized = int(summary.get("uncategorized_count", 0) or 0)
    other = next(
        (item for item in summary.get("categories", []) if item.get("category") == "其他"),
        None,
    )
    if uncategorized > 0:
        uncategorized_headline = f"{uncategorized:,} 笔待归类"
        amount_note = f"，合计 {_money(other.get('amount'))}" if other else ""
        uncategorized_body = (
            f"这些支出未命中通用关键词规则，暂归为「其他」{amount_note}。"
        )
    else:
        uncategorized_headline = "全部分类完成"
        uncategorized_body = "所有支出都命中了通用分类规则，没有未分类项。"

    cards = [
        ("支出最高月份", peak_headline, peak_body),
        ("最大支出类别", top_headline, top_body),
        ("分类覆盖情况", uncategorized_headline, uncategorized_body),
    ]
    items = "".join(
        '<article class="observation">'
        f'<p class="tag">{_escape(tag)}</p>'
        f'<h3 class="headline">{headline}</h3>'
        f"<p>{body}</p>"
        "</article>"
        for tag, headline, body in cards
    )
    return (
        '<section class="obs-section" aria-labelledby="observations-title">'
        '<div class="section-head">'
        '<span class="section-no">03</span>'
        '<div><h2 id="observations-title">本期观察</h2>'
        '<p>从月份、类别和分类覆盖率三个角度，快速读懂这一年的账。</p></div>'
        "</div>"
        f'<div class="observations">{items}</div>'
        "</section>"
    )


def _monthly_table(summary: dict[str, Any]) -> str:
    rows: list[str] = []
    for item in summary.get("monthly", []):
        net = float(item.get("net", 0))
        net_class = "negative" if net < 0 else "positive" if net > 0 else ""
        rows.append(
            "<tr>"
            f'<td class="month-cell">{_escape(item.get("month", ""))}</td>'
            f"<td>{_money(item.get('expense'))}</td>"
            f"<td>{_money(item.get('income'))}</td>"
            f"<td>{_money(item.get('neutral'))}</td>"
            f'<td class="{net_class}">{_money(net)}</td>'
            f"<td>{int(item.get('transaction_count', 0)):,}</td>"
            "</tr>"
        )
    rows_html = "".join(rows) or '<tr><td colspan="6">暂无月度数据。</td></tr>'
    neutral_total = float(summary.get("total_neutral", 0) or 0)
    net_class = "negative" if float(summary.get("net", 0)) < 0 else ""
    return (
        '<section class="panel" id="monthly-table">'
        + _section_head("04", "月度明细", "每个月汇总一行；金额为当月全部交易的合计。")
        + '<div class="table-wrap"><table>'
        "<caption class=\"sr-only\">月度收支明细</caption>"
        "<thead><tr>"
        '<th scope="col">月份</th><th scope="col">支出</th><th scope="col">收入</th>'
        '<th scope="col">中性交易</th><th scope="col">净结余</th><th scope="col">交易笔数</th>'
        "</tr></thead>"
        f"<tbody>{rows_html}</tbody>"
        "<tfoot><tr>"
        "<td>合计</td>"
        f"<td>{_money(summary.get('total_expense'))}</td>"
        f"<td>{_money(summary.get('total_income'))}</td>"
        f"<td>{_money(neutral_total)}</td>"
        f'<td class="{net_class}">{_money(summary.get("net"))}</td>'
        f"<td>{int(summary.get('transaction_count', 0)):,}</td>"
        "</tr></tfoot></table></div>"
        "</section>"
    )


def _category_table(summary: dict[str, Any]) -> str:
    rows: list[str] = []
    for index, item in enumerate(summary.get("categories", []), start=1):
        rows.append(
            "<tr>"
            f'<td class="rank">{index:02d}</td>'
            f'<td class="month-cell">{_escape(item.get("category", ""))}</td>'
            f"<td>{_money(item.get('amount'))}</td>"
            f"<td>{_percent(item.get('share'))}</td>"
            f"<td>{int(item.get('transaction_count', 0)):,}</td>"
            "</tr>"
        )
    rows_html = "".join(rows) or '<tr><td colspan="5">暂无类别数据。</td></tr>'
    return (
        '<section class="panel" id="category-table">'
        + _section_head("05", "类别明细", "仅统计支出；类别由通用关键词规则自动判断。")
        + '<div class="table-wrap"><table>'
        "<caption class=\"sr-only\">支出类别明细</caption>"
        "<thead><tr>"
        '<th scope="col">#</th><th scope="col">类别</th><th scope="col">支出金额</th>'
        '<th scope="col">占比</th><th scope="col">笔数</th>'
        "</tr></thead>"
        f"<tbody>{rows_html}</tbody>"
        "</table></div>"
        "</section>"
    )


def render_report(
    summary: dict[str, Any],
    *,
    is_demo: bool = False,
    title: str = "微信支付账单分析",
) -> str:
    """Render a self-contained HTML report using only aggregate summary fields."""
    safe_title = _escape(title)
    badge = "合成演示数据" if is_demo else "本地生成 · 仅聚合统计"
    badge_class = "demo" if is_demo else "local"
    lede = (
        "这是一份用合成数据生成的展示样例，不对应任何真实用户。"
        "所有月份、类别和金额都由固定随机种子生成，用来演示分析流程与报告样式。"
        if is_demo
        else "本报告在本地生成，只呈现按月份和类别汇总后的统计数字。"
        "原始账单、交易对方和单号不会出现在页面里，页面也不依赖网络资源。"
    )
    date_range = (
        f"{_escape(summary.get('date_start', '—'))} — {_escape(summary.get('date_end', '—'))}"
    )
    generated_on = _escape(summary.get("generated_on", "—"))
    months = int(summary.get("month_count", 0) or 0)
    net = float(summary.get("net", 0) or 0)
    savings = summary.get("savings_rate")
    savings_note = (
        f"储蓄率 {float(savings) * 100:.1f}%" if savings is not None else "本期无收入记录"
    )
    net_class = "negative" if net < 0 else ""
    metrics = "".join(
        [
            _metric(
                "总支出",
                _money(summary.get("total_expense")),
                f"{int(summary.get('expense_count', 0)):,} 笔支出",
                accent="var(--coral)",
            ),
            _metric(
                "总收入",
                _money(summary.get("total_income")),
                f"{int(summary.get('income_count', 0)):,} 笔收入",
                accent="var(--teal-bright)",
            ),
            _metric(
                "净结余",
                _money(net),
                savings_note,
                accent="var(--amber)",
                dark=True,
                value_class=net_class,
            ),
            _metric(
                "月均支出",
                _money(summary.get("average_monthly_expense")),
                f"{months} 个月 · 日均 {_money(summary.get('average_daily_expense'))}",
                accent="var(--amber)",
            ),
            _metric(
                "交易笔数",
                f"{int(summary.get('transaction_count', 0)):,}",
                (
                    f"{int(summary.get('expense_count', 0)):,} 支出 · "
                    f"{int(summary.get('income_count', 0)):,} 收入",
                    f"含 {int(summary.get('neutral_count', 0)):,} 笔中性交易",
                ),
                accent="var(--teal)",
            ),
        ]
    )

    monthly_svg = _monthly_chart(summary)
    category_svg = _category_chart(summary)
    observations = _observations(summary)
    monthly_table = _monthly_table(summary)
    category_table = _category_table(summary)

    if is_demo:
        privacy_extra = (
            "本页使用完全合成的演示数据。" "仓库、报告和导出文件中都不包含任何真实用户的账单明细。"
        )
        limit_note = "演示数据只用于展示方法，不代表任何真实消费习惯。"
    else:
        privacy_extra = "生成后的文件由你自行保管；如需分享，请先检查月份、类别和金额汇总是否敏感。"
        limit_note = "这份报告只用于理解自己的消费结构，不构成财务建议。"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="generator" content="wechat-bill-analyzer {__version__}">
  <title>{safe_title}{" · 合成演示" if is_demo else ""}</title>
  <style>{_CSS}</style>
</head>
<body>
  <div class="page">
    <header class="hero">
      <div class="hero-top">
        <p class="eyebrow">WECHAT PAY · ANNUAL REVIEW</p>
        <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
          <span class="brand"><span class="brand-mark">账</span> BILL ANALYZER</span>
          <span class="badge {badge_class}">{badge}</span>
        </div>
      </div>
      <h1>{safe_title}</h1>
      <p class="lede">{lede}</p>
      <dl class="meta-row">
        <div><dt>账单区间</dt><dd>{date_range}</dd></div>
        <div><dt>覆盖月份</dt><dd>{months} 个月</dd></div>
        <div><dt>生成日期</dt><dd>{generated_on}</dd></div>
      </dl>
      <div class="hero-rule"></div>
    </header>

    <main>
      <section class="metrics" aria-label="核心指标">{metrics}</section>

      <section class="panel" id="monthly" aria-labelledby="monthly-title">
        {_section_head("01", "月度收支", "每个月的钱从哪里来、到哪里去；悬停柱形可查看当月净结余。")}
        <div class="legend">
          <span><i class="expense"></i>支出</span>
          <span><i class="income"></i>收入</span>
        </div>
        <div class="chart-scroll">{monthly_svg}</div>
        <p class="chart-note">单位：人民币元。支出与收入分别统计；中性交易（如提现、零钱通存取）不计入这两根柱形。</p>
      </section>

      <section class="panel" id="categories" aria-labelledby="categories-title">
        {_section_head("02", "支出类别", "按通用关键词规则归类后的支出结构；横向柱形越长，金额越高。")}
        <div class="chart-scroll">{category_svg}</div>
        <p class="chart-note">占比以全部支出为分母。类别只用于粗略观察结构，并非官方分类。</p>
      </section>

      {observations}

      {monthly_table}

      {category_table}
    </main>

    <footer class="privacy">
      <h2>隐私说明</h2>
      <p>本报告只包含按月份、类别汇总后的统计数字，不包含交易对方、商品、交易单号、商户单号、支付方式、备注，也不包含逐笔交易明细。{privacy_extra}</p>
      <p>分类由通用关键词规则自动生成，{limit_note}微信支付导出格式或分类规则变化时，结果可能随之变化。</p>
      <div class="footer-meta">
        <span>微信支付账单分析 · WeChat Bill Analyzer v{__version__}</span>
        <span>离线静态报告 · 无 CDN、无统计脚本、无外部请求</span>
      </div>
    </footer>
  </div>
</body>
</html>
"""
