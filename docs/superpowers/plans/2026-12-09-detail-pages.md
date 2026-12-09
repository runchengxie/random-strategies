# Catalog detail pages implementation plan

Goal: Give each public entry a bilingual, directly addressable page with its method,
evidence scope and stop condition, preserving existing catalog consumers and appearance settings.

Architecture: Extend catalog.v1 with three optional localized fields. Generate escaped
English detail HTML and enhance it using the existing shared app and locale catalog.
No private sources or results enter the generated tree.

Tech stack: Python standard library, plain JavaScript, CSS, unittest and Node tests.

## Tasks

- [x] Test generated detail routes, escaping, relative assets and legacy entry fallback.
- [x] Add optional `method`, `public_evidence`, `stop_condition` fields with strict validation.
- [x] Generate `entries/<id>/index.html`; point cards to these pages.
- [x] Share language and appearance controls; keep list filters specific to the list page.
- [x] Update English and Chinese catalog docs, including the exact published asset scope.
- [x] Run Python, Ruff, Node and build checks; attempt desktop/narrow visual review.
- [x] Deliver through PR and verify deployment before task cleanup.

## Review focus

Unknown fields must still be rejected before output creation. Existing eight-field entries
remain valid. HTML must escape metadata. Missing translations use English, without changing
facts. Nested pages must resolve assets correctly under the GitHub Pages repository prefix.

Verification: 14 Python tests and 7 Node tests passed locally. Ruff lint and format, JavaScript syntax and a three-entry build passed. Visual review depends on browser availability; deployment evidence is recorded externally.
