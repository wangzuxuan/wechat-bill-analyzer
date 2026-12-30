from __future__ import annotations

import calendar
import random
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


DEMO_SEED = 20261230
SHEET_TITLE = "Sheet1"
HEADER_ROW = 18
FIRST_DATA_ROW = 19
HEADER = (
    "交易时间",
    "交易类型",
    "交易对方",
    "商品",
    "收/支",
    "金额(元)",
    "支付方式",
    "当前状态",
    "交易单号",
    "商户单号",
    "备注",
)
_PAYMENTS = ("零钱", "储蓄卡(0000)", "零钱通(0000)")
_PAYMENT_WEIGHTS = (6, 3, 1)


def _money(value: float) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _direction_label(direction: str) -> str:
    return {"expense": "支出", "income": "收入"}.get(direction, "/")


def _build_rows(seed: int) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    rows: list[dict[str, Any]] = []

    def payment() -> str:
        return rng.choices(_PAYMENTS, weights=_PAYMENT_WEIGHTS, k=1)[0]

    def add(
        month: int,
        day: int,
        hour: int,
        minute: int,
        transaction_type: str,
        counterparty: str,
        product: str,
        direction: str,
        amount: float,
        *,
        payment_method: str | None = None,
    ) -> None:
        days = calendar.monthrange(2026, month)[1]
        timestamp = datetime(
            2026,
            month,
            max(1, min(int(day), days)),
            int(hour),
            int(minute),
            rng.randint(0, 59),
        )
        rows.append(
            {
                "timestamp": timestamp,
                "type": transaction_type,
                "counterparty": counterparty,
                "product": product,
                "direction": direction,
                "amount": _money(amount),
                "payment": payment_method or payment(),
                "status": {"expense": "支付成功", "income": "已收钱"}.get(direction, "已完成"),
                "tx": "",
                "merchant": "",
                "note": "",
            }
        )

    def random_day(month: int) -> int:
        return rng.randint(1, calendar.monthrange(2026, month)[1])

    for month in range(1, 13):
        # Meals and drinks: many small, regular transactions.
        for _ in range(rng.randint(10, 14)):
            add(month, random_day(month), rng.randint(6, 9), rng.randint(5, 55),
                "商户消费", "校园食堂", "早餐套餐", "expense", rng.uniform(4.5, 9.5))
        for _ in range(rng.randint(20, 26)):
            day_hour = rng.randint(11, 13) if rng.random() < 0.7 else rng.randint(17, 20)
            add(month, random_day(month), day_hour, rng.randint(5, 55),
                "商户消费", "校园食堂", rng.choice(("午餐两荤一素", "晚餐套餐")),
                "expense", rng.uniform(11.0, 24.0))
        for _ in range(rng.randint(4, 7)):
            add(month, random_day(month), rng.randint(17, 21), rng.randint(5, 55),
                "商户消费", "外卖平台", rng.choice(("午餐外卖", "晚餐外卖")),
                "expense", rng.uniform(18.0, 36.0))
        for _ in range(rng.randint(4, 6)):
            add(month, random_day(month), rng.randint(12, 20), rng.randint(5, 55),
                "扫二维码付款", "校园奶茶店", "珍珠奶茶", "expense", rng.uniform(8.0, 16.0))
        if rng.random() < 0.7:
            add(month, random_day(month), rng.randint(17, 20), rng.randint(5, 55),
                "商户消费", "校外餐厅", "朋友聚餐", "expense", rng.uniform(32.0, 78.0))

        # Daily goods, transport, and sport.
        for _ in range(rng.randint(3, 5)):
            add(month, random_day(month), rng.randint(10, 21), rng.randint(0, 55),
                "商户消费", "生活超市", rng.choice(("日用百货", "洗护用品", "生活用品")),
                "expense", rng.uniform(25.0, 85.0))
        for _ in range(rng.randint(6, 10)):
            add(month, random_day(month), rng.randint(7, 21), rng.randint(0, 55),
                "商户消费", "城市地铁", "地铁票", "expense", rng.uniform(3.0, 6.0))
        for _ in range(rng.randint(2, 4)):
            add(month, random_day(month), rng.randint(7, 20), rng.randint(0, 55),
                "商户消费", "共享单车", "骑行卡", "expense", rng.uniform(1.5, 3.0))
        for _ in range(rng.randint(1, 2)):
            add(month, random_day(month), rng.randint(8, 22), rng.randint(0, 55),
                "商户消费", "出行平台", "打车费用", "expense", rng.uniform(12.0, 38.0))
        for _ in range(rng.randint(2, 4)):
            add(month, random_day(month), rng.randint(15, 21), rng.randint(0, 55),
                "商户消费", "体育馆", "羽毛球场地", "expense", rng.uniform(12.0, 25.0))

        # Recurring digital and learning expenses.
        add(month, 5, 10, 8, "充值缴费", "通信运营商", "话费充值", "expense",
            float(rng.choice((39, 49, 59))), payment_method="零钱")
        add(month, 8, 20, 12, "商户消费", "视频平台", "视频会员", "expense",
            float(rng.choice((15, 19, 25))), payment_method="零钱")
        if rng.random() < 0.45:
            add(month, random_day(month), rng.randint(16, 22), rng.randint(0, 55),
                "商户消费", "影城", "电影票", "expense", rng.uniform(35.0, 55.0))
        if month % 2 == 0 or rng.random() < 0.4:
            add(month, random_day(month), rng.randint(10, 21), rng.randint(0, 55),
                "商户消费", "线上书店", rng.choice(("教材", "课外书")),
                "expense", rng.uniform(25.0, 75.0))

        # A few online purchases each month.
        for _ in range(rng.randint(0, 2)):
            add(month, random_day(month), rng.randint(10, 23), rng.randint(0, 55),
                "商户消费", "线上商城",
                rng.choice(("换季服装", "数码配件", "运动鞋", "耳机")),
                "expense", rng.uniform(59.0, 269.0))

        # Red packets and transfers between friends/family.
        if rng.random() < 0.55:
            add(month, random_day(month), rng.randint(8, 22), rng.randint(0, 55),
                "微信红包", "好友", "微信红包", "expense", float(rng.choice((20, 50, 66, 88, 100, 200))))
        if rng.random() < 0.35:
            add(month, random_day(month), rng.randint(8, 22), rng.randint(0, 55),
                "转账", "好友", "转账", "expense", float(rng.choice((50, 100, 200))))

        # Income: living allowance, part-time work, awards, red packets, refunds.
        add(month, rng.randint(1, 3), 9, 30, "转账", "家人", "生活费转账", "income", 1500.0,
            payment_method="零钱")
        if month in (3, 4, 6, 7, 10, 11, 12):
            add(month, random_day(month), rng.randint(9, 18), rng.randint(0, 55),
                "转账", "兼职平台", "兼职报酬", "income", rng.uniform(400.0, 900.0),
                payment_method="零钱")
        if month == 6:
            add(month, 18, 10, 0, "转账", "学校", "奖助学金", "income", 800.0, payment_method="零钱")
        if month == 9:
            add(month, 16, 10, 0, "转账", "学校", "奖助学金", "income", 1200.0, payment_method="零钱")
        if month == 11:
            add(month, 24, 10, 0, "转账", "学校", "奖助学金", "income", 2000.0, payment_method="零钱")
        if month in (1, 2, 5, 10):
            add(month, random_day(month), rng.randint(8, 22), rng.randint(0, 55),
                "微信红包", "好友", "微信红包", "income", rng.uniform(20.0, 100.0))
        if month in (4, 10):
            add(month, random_day(month), rng.randint(9, 21), rng.randint(0, 55),
                "退款", "线上商城", "订单退款", "income", rng.uniform(30.0, 90.0))

        # Neutral transitions: no spending/income direction.
        for _ in range(rng.randint(2, 3)):
            kind = rng.choice(("零钱提现", "零钱通转入", "零钱通转出"))
            if kind == "零钱提现":
                add(month, random_day(month), rng.randint(9, 21), rng.randint(0, 55),
                    kind, "零钱提现", "/", "neutral",
                    float(rng.choice((200, 300, 500))), payment_method="零钱")
            elif kind == "零钱通转入":
                add(month, random_day(month), rng.randint(9, 21), rng.randint(0, 55),
                    kind, "零钱通", "理财转入", "neutral",
                    float(rng.choice((300, 500, 800))), payment_method="零钱")
            else:
                add(month, random_day(month), rng.randint(9, 21), rng.randint(0, 55),
                    kind, "零钱通", "理财转出", "neutral",
                    float(rng.choice((200, 400))), payment_method="零钱通(0000)")

    # A handful of larger, clearly fictional events give the year some shape.
    special_events = (
        (2, 9, 9, 20, "商户消费", "铁路购票平台", "高铁车票", 172.5),
        (2, 10, 15, 10, "商户消费", "快捷酒店", "住宿两晚", 188.0),
        (2, 17, 12, 0, "微信红包", "家人", "微信红包", 200.0),
        (3, 6, 10, 30, "商户消费", "线上书店", "春季教材", 96.5),
        (4, 18, 16, 20, "商户消费", "线上商城", "换季服装", 239.0),
        (5, 12, 10, 5, "商户消费", "校医院", "门诊挂号", 45.0),
        (6, 8, 20, 15, "商户消费", "技能培训", "线上课程", 399.0),
        (8, 12, 8, 40, "商户消费", "铁路购票平台", "高铁车票", 198.0),
        (8, 13, 15, 0, "商户消费", "快捷酒店", "住宿两晚", 336.0),
        (9, 3, 14, 20, "商户消费", "技能培训", "考试报名", 260.0),
        (10, 2, 21, 10, "商户消费", "线上商城", "数码配件", 299.0),
        (10, 17, 18, 30, "商户消费", "线上商城", "换季服装", 259.0),
        (11, 11, 12, 0, "商户消费", "线上商城", "日用百货", 188.0),
        (12, 20, 9, 10, "商户消费", "铁路购票平台", "寒假回家车票", 176.0),
    )
    for month, day, hour, minute, tx_type, party, product, amount in special_events:
        add(month, day, hour, minute, tx_type, party, product, "expense", amount)

    rows.sort(key=lambda item: item["timestamp"])
    for index, row in enumerate(rows, start=1):
        row["tx"] = f"DEMO-TX-{index:06d}"
        row["merchant"] = f"DEMO-MCH-{index:06d}"
    return rows


def _total(rows: list[dict[str, Any]], direction: str) -> Decimal:
    return sum(
        (Decimal(str(row["amount"])) for row in rows if row["direction"] == direction),
        Decimal("0"),
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _write_workbook(
    target: Path,
    rows: list[dict[str, Any]],
    counts: dict[str, int],
    totals: dict[str, Decimal],
) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = SHEET_TITLE

    metadata = {
        1: "微信支付账单明细（合成演示数据）",
        2: "微信昵称：[演示账号]",
        3: "起始时间：[2026-01-01 00:00:00]",
        4: "导出类型：[全部]",
        5: "导出时间：[2026-12-31 23:59:59]",
        7: f"共{len(rows)}笔记录（合成演示数据）",
        8: f"收入：¥{totals['income']:.2f}",
        9: f"支出：¥{totals['expense']:.2f}",
        10: f"中性交易：¥{totals['neutral']:.2f}",
        11: "注：",
        12: "1. 充值/提现/理财通购买/零钱通存取/信用卡还款等交易，将计入中性交易",
        13: "2. 若交易记录明细无有效内容，则代表该时间段内此微信号无交易",
        14: "3. 本明细仅供个人对账使用",
        15: "4. 本账单中所有时间均为UTC+08",
        17: "----------------------微信支付账单明细列表--------------------",
    }
    for row_number, text in metadata.items():
        sheet.cell(row=row_number, column=1, value=text)
    sheet["A1"].font = Font(bold=True, size=14, color="0F5B52")
    sheet["A1"].alignment = Alignment(vertical="center")

    header_fill = PatternFill("solid", fgColor="0F5B52")
    for column, text in enumerate(HEADER, start=1):
        cell = sheet.cell(row=HEADER_ROW, column=column, value=text)
        cell.fill = header_fill
        cell.font = Font(bold=True, color="FFFDF8", size=11)
        cell.alignment = Alignment(horizontal="center", vertical="center")
    sheet.row_dimensions[HEADER_ROW].height = 22

    for offset, row in enumerate(rows):
        row_number = FIRST_DATA_ROW + offset
        values = (
            row["timestamp"],
            row["type"],
            row["counterparty"],
            row["product"],
            _direction_label(row["direction"]),
            row["amount"],
            row["payment"],
            row["status"],
            row["tx"],
            row["merchant"],
            row["note"],
        )
        for column, value in enumerate(values, start=1):
            cell = sheet.cell(row=row_number, column=column, value=value)
            if column == 1:
                cell.number_format = "yyyy-mm-dd hh:mm:ss"
            elif column == 6:
                cell.number_format = "0.00"

    widths = (20, 16, 18, 22, 8, 12, 16, 14, 22, 22, 10)
    for column, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(column)].width = width
    sheet.freeze_panes = f"A{FIRST_DATA_ROW}"
    sheet.sheet_view.showGridLines = False

    properties = workbook.properties
    properties.creator = "wechat-bill-analyzer demo generator"
    properties.lastModifiedBy = "wechat-bill-analyzer demo generator"
    properties.title = "微信支付账单（合成演示数据）"
    properties.subject = "Synthetic demo data for wechat-bill-analyzer"
    properties.description = "Fully synthetic data; no real user, merchant, bank, or payment records."
    properties.keywords = "synthetic, demo, wechat pay, privacy"
    properties.created = datetime(2026, 12, 31, 0, 0, 0)
    properties.modified = datetime(2026, 12, 31, 0, 0, 0)

    target.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(target)
    workbook.close()


def generate_demo_bill(path: str | Path, seed: int = DEMO_SEED) -> dict[str, Any]:
    """Write a deterministic, fully synthetic WeChat Pay-style workbook.

    The generated workbook uses the same 17-row metadata preamble and 11-column
    header as a typical WeChat Pay export, so the parser can be demonstrated
    without touching a real bill.
    """
    target = Path(path).expanduser()
    rows = _build_rows(int(seed))
    counts = {
        "expense": sum(1 for row in rows if row["direction"] == "expense"),
        "income": sum(1 for row in rows if row["direction"] == "income"),
        "neutral": sum(1 for row in rows if row["direction"] == "neutral"),
    }
    totals = {
        "expense": _total(rows, "expense"),
        "income": _total(rows, "income"),
        "neutral": _total(rows, "neutral"),
    }
    _write_workbook(target, rows, counts, totals)
    return {
        "path": str(target),
        "seed": int(seed),
        "sheet": SHEET_TITLE,
        "header_row": HEADER_ROW,
        "first_data_row": FIRST_DATA_ROW,
        "transaction_count": len(rows),
        "expense_count": counts["expense"],
        "income_count": counts["income"],
        "neutral_count": counts["neutral"],
        "total_expense": float(totals["expense"]),
        "total_income": float(totals["income"]),
        "total_neutral": float(totals["neutral"]),
        "date_start": rows[0]["timestamp"].date().isoformat(),
        "date_end": rows[-1]["timestamp"].date().isoformat(),
    }
