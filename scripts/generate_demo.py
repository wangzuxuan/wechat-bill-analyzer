"""Generate only the synthetic demo workbook."""

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bill_analyzer.demo import generate_demo_bill  # noqa: E402


if __name__ == "__main__":
    target = ROOT / "data" / "demo_bills.synthetic.xlsx"
    info = generate_demo_bill(target)
    print(f"已生成 {info['transaction_count']} 笔合成交易：{info['path']}")
