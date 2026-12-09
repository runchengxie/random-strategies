# Catalog

[简体中文](README.zh-CN.md) · [Browse the website](https://runchengxie.github.io/random-strategies/)

Each JSON file defines one public research direction. Its stable ID is shared by the website and
private experiment references. These entries include hypotheses and data-readiness work; an entry
does not imply an implemented or profitable trading strategy.

Edit the JSON metadata to update a title, question, stage or next evidence requirement. English is
required and authoritative; Simplified Chinese is optional and falls back to English. The website
generates cards from these same files. Detailed methods remain under `docs/`.

Allowed stages are `synthetic_verified`, `protocol` and `data_readiness`. They describe public
artifacts, not private market performance. Topic identifiers are `return_signals`, `liquidity` and
`fundamentals`. Changing language changes presentation only.

The builder rejects unknown fields, duplicate IDs, unknown stages and documentation path escapes.
It publishes only reviewed metadata and fixed website assets. This schema check cannot detect all
identifying or confidential prose; review content before committing it. Keep conversations, source
mappings, market data and generated research results external.

See [catalog development](../docs/catalog.md) for local builds and Pages publishing.
