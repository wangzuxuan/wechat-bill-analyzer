# 微信支付账单分析 · WeChat Bill Analyzer

把微信支付导出的年度账单，整理成一份看得懂、可离线打开的收支报告。  
**只做聚合，不搬运明细；仓库里只有合成演示数据。**

[GitHub 仓库](https://github.com/wangzuxuan/wechat-bill-analyzer) · [在线演示](https://wangzuxuan.github.io/wechat-bill-analyzer/)

![合成演示报告预览](docs/preview.png)

## 演示

- 在线查看：[合成演示报告（GitHub Pages）](https://wangzuxuan.github.io/wechat-bill-analyzer/)
- 本地文件：[reports/demo_report.html](reports/demo_report.html)
- 合成账单文件：[demo_bills.synthetic.xlsx](data/demo_bills.synthetic.xlsx)
- 报告预览图：[docs/preview.png](docs/preview.png)

演示数据由固定随机种子 `20261230` 生成，约 900 笔交易，覆盖 2026 年 12 个月，包含支出、收入和中性交易。它不是任何真实用户的账单，报告上始终带有“合成演示数据”标记。

## 它能做什么

- 读取微信支付导出的 `.xlsx` 账单，自动跳过前面的说明区并定位表头
- 计算总支出、总收入、净结余、储蓄率、月均支出、日均支出
- 按月份汇总支出、收入、中性交易和交易笔数
- 用通用关键词规则给支出分类
- 生成 5 张指标卡、月度收支柱状图、支出类别横向柱状图、本期观察和两张明细表
- 生成完全离线、自包含的 HTML 报告：无 CDN、无外部字体、无 JavaScript、无网络请求
- 导出一份只有月份 / 方向 / 类别 / 笔数 / 取整金额的安全聚合 CSV
- 生成确定性的合成演示账单，方便在没有真实数据时展示功能

整个报告只用 Python + pandas + openpyxl 生成，适合作为数据处理、隐私工程和静态可视化的作品样例。

## 快速开始

需要 Python 3.10 或更高版本（本项目在 Python 3.12 下测试）。

```bash
git clone https://github.com/wangzuxuan/wechat-bill-analyzer.git
cd wechat-bill-analyzer

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 生成合成账单、演示报告、汇总 JSON 和安全聚合 CSV
python -m bill_analyzer demo
```

运行后会在项目内生成：

| 文件 | 内容 |
|---|---|
| `data/demo_bills.synthetic.xlsx` | 合成演示账单，模拟微信支付导出布局 |
| `reports/demo_report.html` | 离线 HTML 报告 |
| `reports/demo_summary.json` | 聚合汇总，带 `is_demo: true` 标记 |
| `reports/demo_safe_aggregates.csv` | 安全聚合示例 |

然后用浏览器打开 `reports/demo_report.html`。

也可以安装为本地命令：

```bash
pip install -e .
wechat-bill-analyzer demo
```

## 分析自己的真实账单

真实账单只留在本机，不需要上传。下面命令中的输入路径可以换成你自己的微信支付账单 `.xlsx`：

```bash
python -m bill_analyzer analyze \
  --input "/path/to/微信支付账单流水文件.xlsx" \
  --report reports/private_report.html \
  --summary-json reports/private_summary.json
```

建议把真实账单的报告写到 `reports/private*` 或项目目录之外。这样即使误操作，也不容易被 Git 提交。

`analyze` 会在终端打印聚合结果，但不会打印交易对方、商品、交易单号或备注。

`--demo` 只用于本项目生成的合成演示账单。解析器会检查账单第一行是否带有“合成演示数据”标记；普通真实账单如果被强行加上 `--demo`，程序会拒绝生成报告，避免把真实数据标成演示数据。

## 导出安全聚合

如果只想分享月份和类别层面的数据，可以使用：

```bash
python -m bill_analyzer export-safe \
  --input "/path/to/微信支付账单流水文件.xlsx" \
  --output reports/private_aggregate.csv \
  --round-to 10 \
  --min-group 3
```

输出的列固定为：

```text
month,direction,category,transaction_count,amount_rounded
```

- `--round-to 10`：金额四舍五入到最近的 10 元
- `--min-group 3`：同一个月、同一方向里，少于 3 笔的类别合并成 `其他（小组汇总）`

详细的数据流、残余风险和公开前检查清单见 [docs/privacy.md](docs/privacy.md)。

> 安全聚合也不是“绝对匿名”。月份、类别、金额和笔数的组合仍可能透露信息。公开前请自己再看一遍，尤其是金额较大或类别特殊的月份。

## 隐私设计

1. **输入文件只读**：程序只读取账单，不会修改原文件。
2. **字段最小化**：解析结果只保留分类所需的六个字段：`timestamp`、`type`、`counterparty`、`product`、`direction`、`amount`。交易单号、商户单号、支付方式、当前状态、备注不会保留在 DataFrame 里，也不参与分类和报告。
3. **报告只吃汇总**：报告生成器只接收按月份 / 类别聚合后的 `summary`，拿不到逐笔交易，也就无法显示交易对方、商品、单号或精确时间。
4. **全程离线**：没有上传逻辑、没有统计脚本、没有外部资源请求。
5. **演示数据合成**：公开仓库不包含真实账单。合成账单中的商户名、商品、交易单号和支付方式全部是虚构的（例如 `储蓄卡(0000)`、`DEMO-TX-000001`）。

更完整的说明见 [docs/privacy.md](docs/privacy.md)。

## 项目结构

```text
wechat-bill-analyzer/
├── bill_analyzer/
│   ├── parser.py      # 读取 xlsx，只保留分析所需字段
│   ├── rules.py       # 通用关键词分类规则
│   ├── analysis.py    # 汇总统计
│   ├── privacy.py     # 安全聚合与去标识化
│   ├── report.py      # 自包含 HTML / SVG 报告
│   ├── demo.py        # 确定性合成账单生成器
│   └── cli.py         # demo / analyze / export-safe
├── data/
│   ├── demo_bills.synthetic.xlsx
│   └── README.md
├── reports/
│   ├── demo_report.html
│   ├── demo_summary.json
│   └── demo_safe_aggregates.csv
├── docs/
│   ├── preview.png
│   └── privacy.md
├── scripts/
│   └── generate_demo.py
├── tests/
├── README.md
├── index.html            # GitHub Pages 入口，跳转到演示报告
├── .nojekyll             # 让 GitHub Pages 直接托管静态报告
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── .gitignore
```

## 运行测试

```bash
python -m unittest discover -s tests -v
```

测试覆盖：

- 合成账单的布局、行数、金额和日期范围
- 解析器只保留最小字段、正确统计跳过行
- 汇总金额与手算一致、月度与类别聚合正确
- 安全聚合的列契约、小组合并、金额取整
- 报告包含预期章节、隐私声明、合成标记，且不含合成商户名 / 单号 / 银行卡尾号
- HTML 可解析、完全离线
- 命令行 `analyze` 与 `export-safe` 的端到端行为
- `--demo` 只能用于带合成标记的账单

## 分类规则与已知限制

- 分类使用通用的中英文关键词，不是微信官方分类，也不是机器学习模型。它只能帮助粗略观察支出结构，不能直接当作精确的会计分类。
- **净结余 = 收入 − 支出**。提现、零钱通存取等“中性交易”会单独统计，不计入净结余。
- 仅支持微信支付导出的 `.xlsx` 结构；微信若调整导出格式，解析器可能需要同步更新。
- 当前只面向个人账单，不处理多人合并、币种换算、发票或税务口径。
- 演示数据纯属虚构，不代表任何真实消费习惯。
- 本项目不是财务建议、税务建议或投资建议。

## 许可证

[MIT](LICENSE)
