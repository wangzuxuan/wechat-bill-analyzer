from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .analysis import analyze
from .demo import DEMO_SEED, generate_demo_bill
from .parser import BillFormatError, read_bill
from .privacy import SAFE_COLUMNS, build_safe_aggregate
from .report import render_report


ROOT = Path(__file__).resolve().parent.parent


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("必须为正整数")
    return number


def _write_text(path: Path, text: str) -> Path:
    path = path.expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _summary_payload(summary: dict, *, is_demo: bool) -> dict:
    payload = {"is_demo": bool(is_demo), **summary}
    if is_demo:
        payload["data_note"] = "合成演示数据，不对应任何真实用户或真实交易。"
    return payload


def _print_summary(summary: dict) -> None:
    print(
        f"交易笔数：{summary['transaction_count']:,} "
        f"（支出 {summary['expense_count']:,} / 收入 {summary['income_count']:,} / "
        f"中性 {summary['neutral_count']:,}）"
    )
    print(f"账单区间：{summary['date_start']} 至 {summary['date_end']}（{summary['month_count']} 个月）")
    print(
        f"总支出：¥{summary['total_expense']:,.2f}　"
        f"总收入：¥{summary['total_income']:,.2f}　"
        f"净结余：¥{summary['net']:,.2f}"
    )
    print(f"未分类支出：{summary['uncategorized_count']:,} 笔")
    if summary.get("skipped_rows"):
        print(f"解析时跳过：{summary['skipped_rows']} 行（时间或金额无法识别）", file=sys.stderr)


def run_demo(args: argparse.Namespace) -> int:
    data_dir = ROOT / "data"
    reports_dir = ROOT / "reports"
    data_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    bill_path = data_dir / "demo_bills.synthetic.xlsx"
    info = generate_demo_bill(bill_path, seed=args.seed)
    frame = read_bill(bill_path)
    summary, categorized = analyze(frame)

    report_path = _write_text(
        reports_dir / "demo_report.html",
        render_report(summary, is_demo=True),
    )
    summary_path = _write_text(
        reports_dir / "demo_summary.json",
        json.dumps(_summary_payload(summary, is_demo=True), ensure_ascii=False, indent=2) + "\n",
    )
    safe = build_safe_aggregate(categorized, round_to=10, min_group_size=3)
    safe_path = reports_dir / "demo_safe_aggregates.csv"
    safe.to_csv(safe_path, index=False, encoding="utf-8-sig")

    print("已生成合成演示项目：")
    print(f"  合成账单：{info['path']}")
    print(f"  演示报告：{report_path}")
    print(f"  汇总 JSON：{summary_path}")
    print(f"  安全聚合：{safe_path}")
    print()
    _print_summary(summary)
    print(f"安全聚合行数：{len(safe):,}（字段：{', '.join(SAFE_COLUMNS)}）")
    return 0


def run_analyze(args: argparse.Namespace) -> int:
    frame = read_bill(args.input)
    marker = bool(frame.attrs.get("is_demo", False))
    if args.demo and not marker:
        print(
            "错误：--demo 只能用于带“合成演示数据”标记的演示账单；"
            "该文件没有这个标记，已拒绝生成报告。",
            file=sys.stderr,
        )
        return 2
    is_demo = bool(args.demo or marker)
    summary, _ = analyze(frame)
    payload = _summary_payload(summary, is_demo=is_demo)

    if args.report:
        report_path = _write_text(
            Path(args.report),
            render_report(summary, is_demo=is_demo),
        )
        print(f"报告已写入：{report_path}")
    if args.summary_json:
        summary_path = _write_text(
            Path(args.summary_json),
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        )
        print(f"汇总已写入：{summary_path}")
    print()
    _print_summary(summary)
    if not args.report and not args.summary_json:
        print("\n（未指定输出文件，仅打印汇总。可用 --report / --summary-json 保存。）")
    return 0


def run_export_safe(args: argparse.Namespace) -> int:
    frame = read_bill(args.input)
    _, categorized = analyze(frame)
    safe = build_safe_aggregate(
        categorized,
        round_to=args.round_to,
        min_group_size=args.min_group,
    )
    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    safe.to_csv(output, index=False, encoding="utf-8-sig")
    print(f"已导出安全聚合：{output}")
    print(f"行数：{len(safe):,}　字段：{', '.join(SAFE_COLUMNS)}")
    print(
        f"规则：金额按 {args.round_to} 元取整；同月同方向少于 {args.min_group} 笔的类别合并为“其他（小组汇总）”。"
    )
    print("提示：月份 + 类别 + 金额仍可能具有可识别性，公开前请先人工检查。")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m bill_analyzer",
        description="在本地分析微信支付账单，并生成脱敏的离线 HTML 报告。",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo = subparsers.add_parser("demo", help="生成合成演示账单、报告和汇总文件")
    demo.add_argument("--seed", type=int, default=DEMO_SEED, help="合成数据随机种子")
    demo.set_defaults(func=run_demo)

    analyze_parser = subparsers.add_parser("analyze", help="分析账单并生成报告 / 汇总 JSON")
    analyze_parser.add_argument("--input", required=True, help="微信支付账单 .xlsx 文件")
    analyze_parser.add_argument("--report", help="输出 HTML 报告的路径")
    analyze_parser.add_argument("--summary-json", help="输出汇总 JSON 的路径")
    analyze_parser.add_argument("--demo", action="store_true", help="标记为合成演示数据")
    analyze_parser.set_defaults(func=run_analyze)

    export_parser = subparsers.add_parser("export-safe", help="导出仅含月份 / 类别 / 金额的安全聚合 CSV")
    export_parser.add_argument("--input", required=True, help="微信支付账单 .xlsx 文件")
    export_parser.add_argument("--output", required=True, help="输出 CSV 的路径")
    export_parser.add_argument("--round-to", type=_positive_int, default=10, help="金额取整步长，默认 10 元")
    export_parser.add_argument("--min-group", type=_positive_int, default=3, help="小组最少笔数，默认 3")
    export_parser.set_defaults(func=run_export_safe)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (BillFormatError, FileNotFoundError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
