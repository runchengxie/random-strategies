# 目录开发与 Pages

[English](catalog.md)

公开条目的事实保存在 `catalog/*.json`，界面文本保存在 `site/locales.json`。
生成器只用 Python 标准库，先生成可直接阅读的英文页面，再用少量 JavaScript 提供主题与阶段筛选、
文本搜索和语言切换。条件允许时用本地存储保留语言选择，未知语言回退到英文。
JavaScript 或元数据请求不可用时，初始英文卡片仍可阅读。页面不包含统计追踪、私有数据请求或后端。

```powershell
uv run --locked python scripts/build_catalog.py --output "$env:DATA_ROOT/random-strategies/site-preview-001"
uv run --locked python -m http.server 8093 --directory "$env:DATA_ROOT/random-strategies/site-preview-001" --bind 127.0.0.1
```

输出应使用仓库外的新目录。生成或复制的文件只有 `index.html`、`catalog.json`、`locales.json`、
`app.js`、`styles.css`、`catalog-core.mjs`、`theme.js` 和 `.nojekyll`，
以及 `entries/<id>/index.html`。条目旁的其他文件不会发布。
生成器先校验文档目标和元数据，再创建输出目录。检查通过无法证明文字适合公开或实验具有市场收益。

CI 在 Windows、Linux 和 Python 3.11、3.13 上检验构建及拒绝边界。
Node.js 24 内置测试核对语言回退、稳定标识筛选和双语搜索，确认条目事实没有随语言改变。
运行命令为 `node --test tests/catalog-core.test.mjs`，没有 npm 依赖。
`Pages` 只在 `main` 上运行，重复静态检查与测试，构建到 runner 临时目录，再上传这个明确目录，
通过 `github-pages` 环境部署。官方 Actions 固定到提交，只有部署任务具有 Pages 写入和 OIDC 权限。
artifact 保留一天。仓库 Pages 设置需要选择自定义 Actions 工作流，无需自定义域名。
预期地址为 <https://runchengxie.github.io/random-strategies/>。

合并、工作流成功和线上页面可访问分别验证，源码与实际部署证据保存在仓库外的任务记录中。
仓库或网站公开不改变私有研究的存储边界。配置依据见英文说明中的 GitHub 官方链接。

## 外观

页头可选择跟随系统、浅色或深色。跟随系统会响应浏览器的颜色偏好。浏览器允许本地存储时，网页会保存手动选择，并在显示页面前应用。外观设置保持语言和研究内容不变。

## 条目详情页

卡片链接到固定的 `entries/<id>/` 页面。详情页说明研究问题、方法、公开证据、停止条件和下一步需要的证据，
并链接到完整文档。关闭 JavaScript 后仍可阅读英文内容，嵌套页面也支持语言和外观切换。
`random-strategies.catalog.v1` 新增可选的本地化字段 `method`、`public_evidence` 和 `stop_condition`。
旧条目缺少这些字段时显示尚未说明。
