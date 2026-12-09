# 研究目录

[English](README.md) · [浏览网站](https://runchengxie.github.io/random-strategies/)

每个 JSON 文件记录一个公开研究方向，稳定标识与网页、私有实验引用保持一致。
目录也包含假设和数据准备工作，条目存在不代表已经实现交易策略或证明收益。

标题、问题、阶段和下一步证据直接在 JSON 中维护，网页从同一份文件生成卡片。
英文必填并作为事实依据，中文可选，缺失时回退到英文。详细方法继续放在 `docs/`。

阶段取 `synthetic_verified`、`protocol` 或 `data_readiness`，说明公开产物，不表示私有行情表现。
主题标识为 `return_signals`、`liquidity` 和 `fundamentals`。切换语言只影响呈现。

生成器拒绝未知字段、重复标识、未知阶段和越界文档路径，只发布经审阅的元数据与固定网页资源。
schema 检查无法识别所有身份信息或机密文字，提交前仍需核对内容。
聊天原文、来源映射、行情和生成结果继续放在仓库外。

本地构建和 Pages 发布见[目录开发说明](../docs/catalog.zh-CN.md)。
