# Random Strategies

[English](README.md)

这个项目保存独立定义的量化研究实验，并提供可运行的合成示例。
线索可以来自讨论、论文或市场观察。每个实验先写清假设和口径，再查看结果。

这里发布可独立说明的方法、测试样例和公开证据。研究团队在原研究项目中持续记录完整过程，包括待验证的想法和已经否定的方案。详见[发布范围](docs/research.zh-CN.md)。

浏览[研究目录网站](https://runchengxie.github.io/random-strategies/)或[源码条目](catalog/README.zh-CN.md)。
每个条目说明研究问题、公开证据阶段和下一步需要的证据。

## 运行示例

安装 Python 3.11 及以上版本和 [uv](https://docs.astral.sh/uv/)，然后运行。

```powershell
uv sync --locked
$env:DATA_ROOT = 'D:\research-data'
uv run --locked python research.py --demo --output "$env:DATA_ROOT/random-strategies/demo-001"
```

`DATA_ROOT` 应指向仓库外的绝对目录。命令创建新的结果目录，生成 `daily.csv`
和 `receipt.json`，已有目录会被保留。示例中的股票和收益均为合成数据。

## 当前实验

固定筛选实验以总收益反转排名前 20% 的篮子为基线，排除过去日内涨幅最高的 20%。
一个版本将剔除部分保留为现金，另一个版本补足原有持仓数量。
输出保留缺失报价和执行风险计数，只作为参考价诊断，不作为账户业绩。

使用外部 CSV 时，将 `--demo` 换为 `--input`。
[数据契约](docs/contracts.zh-CN.md)说明输入字段和输出含义。
[研究流程](docs/research.zh-CN.md)说明证据与隐私边界。
[实验索引](docs/experiments/index.zh-CN.md)列出方法、证据阶段和待解决问题。
[开发与 CI](docs/development.zh-CN.md)列出验证命令。

[实验回执与影子跟踪](docs/runs.zh-CN.md)说明输入快照、冻结模拟计划和后续参考价观察。

聊天原文、来源身份、图片、私有行情和真实研究结果放在仓库外。公开 CI 只用合成数据。
项目没有连接聊天客户端、获取密钥、连接券商或执行订单的功能。
