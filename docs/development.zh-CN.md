# 开发与 CI

[English](development.md)

```sh
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m unittest discover -s tests -v
git diff --check
```

运行时代码只用 Python 标准库，Ruff 是唯一锁定的开发依赖。
当前未配置类型检查、覆盖率门禁或独立依赖安全扫描任务。
测试覆盖缺失持仓、现金权重、补仓、输入校验、执行状态和命令行示例，所有样本均为合成数据。
系统临时目录不可写时，先将 `TMPDIR` 指向仓库外可写目录，再运行测试。
命令行入口继续检查输出目录，避免将结果写入源码。

CI 在 GitHub 标准 Linux 和 Windows 托管 runner 上测试 Python 3.11、3.13 及默认目录构建。
Linux 静态检查安装锁定的开发环境。CI 使用只读仓库权限，限制运行时间，取消被新运行替代的任务，
不使用秘密凭据，也不上传 artifact。独立的 [Pages 工作流](catalog.zh-CN.md)只上传构建后的公开页面，
部署任务具有限定的发布权限。私有行情研究不会自动运行。
CI 通过只能证明代码和合成契约检查通过，无法验证市场假设或下游采用情况。

仓库可见性、合并、发布、部署和外部采用分别记录，只报告已有远端证据的状态。
