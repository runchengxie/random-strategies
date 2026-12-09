# 实验回执与影子跟踪

[English](runs.md)

`experiment.py` 为固定筛选实验保存可复查的运行记录。`shadow.py` 先冻结模拟持仓，后续再补充观察。
输入快照、计划、日志和结果都保存在仓库外。这些入口不连接券商，也不下单。命令由使用者手动触发，项目不安装定时任务。

## 统一回执

```powershell
uv run --locked python experiment.py --demo --output "$env:DATA_ROOT/random-strategies/demo-receipt-001"
uv run --locked python experiment.py --input 'D:\research-inputs\panel.csv' --output "$env:DATA_ROOT/random-strategies/run-001"
```

包装入口通过子进程调用原有 `research.py`，保持它的代码和契约不变。原来的 `daily.csv` 和 `receipt.json`
写入 `diagnostics/`。已有消费者仍可单独运行或复制 `research.py`，新入口需要同时保留 `run_records.py`。

`run-receipt.json` 使用 `random-strategies.run.v1`。它记录实验与假设、参数、实际 UTC 起止时间、Python 版本，
以及可获取的 Git 版本、工作区修改状态、实现文件哈希、输入快照哈希和产物哈希。
`requested_inputs` 列出预期输入角色，`inputs` 列出已保存快照的角色及其 SHA-256。
清单路径使用输出目录内的相对角色名，不记录原始私有路径。回执和日志仍可能包含私有研究信息，应保存在仓库外。

运行失败会返回非零退出码，将 `status` 设为 `failed`，并保留 `failure.log`。
子进程已启动时，还会保存其标准输出、错误输出和退出码。`completed` 只说明命令完成，不表示结果为正。
输出位置无效或目录已存在时，命令会在写入前拒绝执行，保留旧结果。进程被强制终止或存储失败时，
可能留下 `running` 或不完整回执，需要单独检查。哈希用于相对可信回执检测变更，不提供数字签名。

## 冻结模拟计划

输入为仓库外的 UTF-8 CSV，列名必须完全一致。

```csv
signal_date,symbol,cohort,day_reversal,total_reversal,signal_status,execution_status
2020-01-03,SYNTH-01,synthetic,0.1,0.2,available,unknown
2020-01-03,SYNTH-02,synthetic,,,missing,suspended
```

这两行只说明字段。每个样本组和日期至少需要十个可用信号才能形成篮子。
`available` 行的信号必须为有限数值，`missing` 行必须留空。额外字段会被拒绝，包括未来收益。
日期使用 `YYYY-MM-DD`，样本组、日期与证券标识的组合不得重复。
执行状态可为 `clear`、`risk`、`unknown`、`suspended` 或 `at_limit`，这些来源观察不代表订单已成交。

日历 CSV 只有 `trade_date` 一列，交易日必须升序且不重复，覆盖每个信号日及之后至少十个交易日。
使用者负责提供对应市场的正确日历。合成日历可使用虚构日期，运行时加上 `--synthetic`。

```powershell
uv run --locked python shadow.py freeze --signals 'D:\research-inputs\signals.csv' --calendar 'D:\research-inputs\calendar.csv' --output "$env:DATA_ROOT/random-strategies/plan-001"
```

规则沿用固定筛选实验的排序和证券标识并列处理方式。总收益反转得分最高的 `floor(可用数量 / 5)` 只股票形成基线，
日内反转得分最低的同数量股票形成排除组。基线、保留现金和补足持仓分别冻结，原始单只权重为 `1 / 入选数量`。
缺失信号保留在输入快照和覆盖计数中。存在缺失时，按可用信号选股的计划标为 `partial_universe`，
表示样本已缩小。可用信号不足十个时记为 `insufficient_signals`，不生成持仓。

参考入场日为下一交易日，参考退出日为信号日之后第十个交易日。`plan.json` 保存实际创建时间。
按 UTC+08:00 日期判断，计划在入场日之前创建时标为 `pre_entry_snapshot`，其余标为 `retrospective`。
这个保守日期检查无法认证数据当时可得、交易所时段、历史时点完整性或未被研究过的留出样本。
使用者仍需核对股票池和特征定义。各版本是独立研究篮子，未合并为组合账户。

## 观察冻结计划

报价输入来自同一份外部快照，列名必须完全一致。

```csv
trade_date,symbol,open,close,adj_factor,execution_status
2020-01-06,SYNTH-01,100,101,1,unknown
```

价格使用未复权原价。两个端点的复权因子必须来自同一份快照，并使用绝对因子。
数值必须为正的有限数或留空。不要混用不同下载批次中基准已变化的复权价。
文件哈希可以标识提交的快照，无法核实供应商来源。重复的日期与证券标识、晚于 `--as-of` 的报价行都会被拒绝。
尚无观察时，可提供只有表头的文件。

```powershell
uv run --locked python shadow.py checkpoint --plan "$env:DATA_ROOT/random-strategies/plan-001/plan.json" --prices 'D:\research-inputs\prices.csv' --as-of 2020-01-17 --output "$env:DATA_ROOT/random-strategies/checkpoint-001"
```

检查入口先用已完成的冻结回执核对计划哈希，再写入计划目录之外的新目录，不修改原计划。
计划、冻结回执和报价都会保存快照。`--as-of` 默认为 UTC+08:00 当天，不接受未来日期。
使用当天数据时，需要等所需收盘价可用，单凭日期无法认证已收盘。

退出日之前，持仓状态为 `pending`，收益留空。到期后若缺少入场开盘价、退出收盘价或任一复权因子，记为 `missing_price`。
数据完整时，参考收益为 `(退出收盘价 / 入场开盘价) * (退出因子 / 入场因子) - 1`。
端点有停牌、涨跌停或风险标记时记为 `execution_risk`，端点执行情况未知时记为 `execution_unknown`。
两个端点均明确时记为 `reference_only`，不代表实际成交。端点原始状态和信号时的执行标记都保留在持仓记录中。

篮子保留冻结权重与现金。任一持仓报价缺失，篮子收益就留空，不对剩余股票重新分配权重。
全现金版本只有在到期且原计划有效时才记零收益。篮子记录保留覆盖范围与创建时点的判断。
目前未模拟费用、滑点、延迟退出、实际成交或重叠计划间的资金共享。
所有 schema 中的 `executable_performance_supported` 都保持为 false。
