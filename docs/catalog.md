# Catalog development and Pages

[简体中文](catalog.zh-CN.md)

The source of public entry facts is `catalog/*.json`. UI strings live in `site/locales.json`.
The Python standard-library builder generates an English-readable initial page and a small
JavaScript enhancement for topic/stage filters, text search and explicit language selection.
Selection is retained in local storage when available; unknown languages fall back to English.
With JavaScript or metadata requests unavailable, the initial English cards remain readable.
No analytics, private-data requests or backend services are included.

```sh
uv run --locked python scripts/build_catalog.py --output "$DATA_ROOT/random-strategies/site-preview-001"
uv run --locked python -m http.server 8093 --directory "$DATA_ROOT/random-strategies/site-preview-001" --bind 127.0.0.1
```

Use a new external output directory. Only `index.html`, `catalog.json`, `locales.json`, `app.js`,
`styles.css`, `catalog-core.mjs`, `theme.js` and `.nojekyll`, plus
`entries/<id>/index.html`, are generated/copied. Files beside catalog entries are not published.
The builder validates documentation targets and metadata schema before creating the output.
It does not establish that the prose is safe to publish or that an experiment works in markets.

CI tests the build and rejection boundaries on Windows/Linux and Python 3.11/3.13.
Node.js 24 built-in tests check locale fallback, stable filtering and bilingual search without
changing entry facts. There are no npm dependencies. Run `node --test tests/catalog-core.test.mjs`.
`Pages` runs only for `main`, repeats lint/tests, builds into the runner's temporary directory,
uploads that exact directory and deploys through the `github-pages` environment. Official actions
are pinned to commits; the deploy job alone receives Pages write and OIDC permissions.
The artifact retention is one day. Repository Pages settings must select a custom Actions workflow.
No custom domain is required. The intended URL is
<https://runchengxie.github.io/random-strategies/>.

A merge, successful workflow and reachable deployed site are distinct checks. Preserve source
revision and actual deployment evidence in external task records. Private research remains external
regardless of repository or website visibility. See the [GitHub Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Appearance

The header offers System, Light and Dark appearance settings. System follows the browser preference. A manual choice is saved in local browser storage when available and applied before the page is painted. Language and research facts stay unchanged.

## Entry pages

Cards link to stable `entries/<id>/` pages. Each page shows the question, method, public
evidence, stop condition and next evidence requirement, with a link to the full source document.
English remains readable without JavaScript. Language and appearance controls also work on these
nested pages. The optional localized fields `method`, `public_evidence` and `stop_condition`
extend `random-strategies.catalog.v1`; entries without them show Not specified.
