from __future__ import annotations

import unicodedata
from collections.abc import Iterable, Sequence

import pandas as pd


# Generic, public-safe rules. They intentionally avoid personal merchant names.
# The first matching category wins. Edit this list if your own categories differ.
DEFAULT_CATEGORIES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "餐饮美食",
        (
            "食堂", "早餐", "午餐", "晚餐", "夜宵", "外卖", "餐饮", "饭店", "餐厅",
            "面馆", "米粉", "米线", "小吃", "烧烤", "火锅", "咖啡", "奶茶", "茶饮", "饮品",
            "水果", "生鲜", "零食", "蛋糕", "面包", "汉堡", "炸鸡", "食品",
            "包子", "饺子", "馄饨", "麻辣烫", "冒菜", "黄焖鸡", "冷面", "双人餐",
            "美团", "饿了么",
        ),
    ),
    (
        "日用购物",
        (
            "超市", "便利店", "日用", "百货", "服饰", "服装", "鞋", "箱包", "淘宝",
            "天猫", "京东", "拼多多", "闲鱼", "商城", "旗舰店", "专卖店", "数码",
            "电子", "家电", "手机", "电脑", "耳机", "美妆", "个护", "理发", "剪发",
            "t恤", "钱包", "牙刷", "洗衣", "洗浴", "抖音", "快手", "唯品会", "得物",
            "快递", "菜鸟", "驿站",
        ),
    ),
    (
        "交通出行",
        (
            "滴滴", "高德", "打车", "出租车", "公交", "地铁", "铁路", "高铁",
            "火车", "机票", "航空", "车票", "单车", "骑行", "哈啰", "停车", "加油",
            "充电", "高速",
        ),
    ),
    (
        "居住通讯",
        (
            "住宿", "酒店", "宾馆", "民宿", "房租", "水费", "电费", "燃气",
            "物业", "话费", "流量", "宽带", "通信", "电信", "联通", "中国移动",
            "移动通信", "移动话费",
        ),
    ),
    (
        "学习提升",
        ("学费", "教材", "书籍", "书店", "考试", "培训", "课程", "打印", "复印", "文具", "学校"),
    ),
    (
        "医疗健康",
        ("医院", "药店", "药房", "诊所", "体检", "挂号", "药品", "医疗",
         "眼镜", "口腔", "牙科", "配镜"),
    ),
    (
        "运动娱乐",
        (
            "运动", "健身", "球馆", "球场", "电影", "影院", "游戏", "steam",
            "会员", "视频", "音乐", "ktv", "旅游", "景点", "门票",
            "网吧", "网咖",
        ),
    ),
    ("转账人情", ("转账", "红包", "群收款")),
)


def _normalize(value: object) -> str:
    return unicodedata.normalize("NFKC", str(value or "")).casefold()


def classify_expense(
    transaction_type: str,
    counterparty: str,
    product: str,
    categories: Sequence[tuple[str, Iterable[str]]] | None = None,
) -> str:
    """Classify an expense using generic keyword groups."""
    text = _normalize(" ".join((transaction_type, counterparty, product)))
    rules = categories or DEFAULT_CATEGORIES
    for category, keywords in rules:
        if any(_normalize(keyword) in text for keyword in keywords):
            return category
    return "其他"


def apply_categories(
    frame: pd.DataFrame,
    categories: Sequence[tuple[str, Iterable[str]]] | None = None,
) -> pd.DataFrame:
    """Attach a category column; only expenses receive a spending category."""
    result = frame.copy()

    def category_for(row: pd.Series) -> str:
        if row["direction"] == "expense":
            return classify_expense(row.get("type", ""), row.get("counterparty", ""), row.get("product", ""), categories)
        if row["direction"] == "income":
            return "收入"
        return "中性交易"

    result["category"] = result.apply(category_for, axis=1)
    return result
