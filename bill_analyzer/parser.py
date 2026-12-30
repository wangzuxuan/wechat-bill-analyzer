from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl import load_workbook


class BillFormatError(ValueError):
    """Raised when a workbook is not in the expected WeChat Pay export layout."""


COLUMNS = ("timestamp", "type", "counterparty", "product", "direction", "amount")
SUPPORTED_SOURCES = {
    "交易时间",
    "交易类型",
    "交易对方",
    "商品",
    "收/支",
    "金额(元)",
}


def _text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _parse_amount(value: Any) -> float:
    if value is None or isinstance(value, bool):
        return float("nan")
    raw = _text(value).replace(",", "").replace("¥", "").replace("￥", "").replace("元", "")
    if not raw:
        return float("nan")
    try:
        return float(Decimal(raw))
    except InvalidOperation:
        return float("nan")


def _parse_datetime(value: Any) -> pd.Timestamp:
    if value is None:
        return pd.NaT
    if isinstance(value, datetime):
        return pd.Timestamp(value)
    return pd.to_datetime(value, errors="coerce")


def read_bill(path: str | Path) -> pd.DataFrame:
    """Read a WeChat Pay .xlsx export into a minimal, analysis-only DataFrame.

    The parser deliberately keeps only fields needed for category aggregation:
    timestamp, transaction type, counterparty, product, direction, and amount.
    Order IDs, merchant IDs, payment methods, status text, and notes are not
    loaded into the returned DataFrame at all.
    """
    source = Path(path).expanduser()
    if not source.exists():
        raise FileNotFoundError(f"找不到账单文件：{source}")
    if source.suffix.lower() != ".xlsx":
        raise BillFormatError("目前只支持微信支付导出的 .xlsx 文件。")

    workbook = load_workbook(source, read_only=True, data_only=True)
    try:
        sheet = workbook.active
        header_index: int | None = None
        header: list[str] | None = None
        demo_marker = False
        for row_index, row in enumerate(sheet.iter_rows(values_only=True), start=1):
            if row_index == 1 and row and "合成演示数据" in _text(row[0]):
                demo_marker = True
            if row and _text(row[0]) == "交易时间":
                header_index = row_index
                header = [_text(cell) for cell in row]
                break
        if header is None or header_index is None:
            raise BillFormatError("没有找到“交易时间”表头；请确认上传的是微信支付导出的账单。")

        missing = [name for name in SUPPORTED_SOURCES if name not in header]
        if missing:
            raise BillFormatError("账单缺少必要列：" + "、".join(missing))

        index = {name: header.index(name) for name in SUPPORTED_SOURCES}
        records: list[dict[str, Any]] = []
        skipped = 0

        def cell(row: tuple[Any, ...], name: str) -> Any:
            position = index[name]
            return row[position] if position < len(row) else None

        for row in sheet.iter_rows(min_row=header_index + 1, values_only=True):
            if not row or not any(value is not None and str(value).strip() for value in row):
                continue
            timestamp = _parse_datetime(cell(row, "交易时间"))
            amount = _parse_amount(cell(row, "金额(元)"))
            if pd.isna(timestamp) or pd.isna(amount):
                skipped += 1
                continue
            raw_direction = _text(cell(row, "收/支"))
            direction = {"支出": "expense", "收入": "income"}.get(raw_direction, "neutral")
            records.append(
                {
                    "timestamp": timestamp,
                    "type": _text(cell(row, "交易类型")),
                    "counterparty": _text(cell(row, "交易对方")),
                    "product": _text(cell(row, "商品")),
                    "direction": direction,
                    "amount": amount,
                }
            )
    finally:
        workbook.close()

    frame = pd.DataFrame.from_records(records, columns=list(COLUMNS))
    if not frame.empty:
        frame["timestamp"] = pd.to_datetime(frame["timestamp"], errors="coerce")
        frame["amount"] = pd.to_numeric(frame["amount"], errors="coerce")
        frame = frame.dropna(subset=["timestamp", "amount"]).reset_index(drop=True)
    frame.attrs["skipped_rows"] = skipped
    frame.attrs["is_demo"] = demo_marker
    return frame
