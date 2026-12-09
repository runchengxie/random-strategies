"""Build only reviewed catalog metadata and fixed assets into an external directory."""

import argparse
import html
import json
import re
import shutil
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/runchengxie/random-strategies"
FIELDS = {"id", "topic", "stage", "title", "summary", "question", "next_step", "docs"}
DETAIL_FIELDS = {"method", "public_evidence", "stop_condition"}
TOPICS = {"return_signals", "liquidity", "fundamentals"}
STAGES = {"synthetic_verified", "protocol", "data_readiness"}


def load_entries(directory: Path) -> list[dict]:
    entries = []
    seen = set()
    for path in sorted(directory.glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        if (
            not isinstance(item, dict)
            or not FIELDS <= set(item)
            or set(item) - FIELDS - DETAIL_FIELDS
        ):
            raise ValueError("unsupported or missing catalog fields")
        if not isinstance(item["id"], str) or not re.fullmatch(r"[a-z][a-z0-9-]*", item["id"]):
            raise ValueError("invalid stable identifier")
        if item["id"] in seen or item["topic"] not in TOPICS or item["stage"] not in STAGES:
            raise ValueError("duplicate identifier, unknown topic or unknown stage")
        seen.add(item["id"])
        for field in [
            "title",
            "summary",
            "question",
            "next_step",
            "docs",
            *sorted(DETAIL_FIELDS & set(item)),
        ]:
            values = item[field]
            if not isinstance(values, dict) or "en" not in values or set(values) - {"en", "zh-CN"}:
                raise ValueError("invalid locale mapping")
            for value in values.values():
                if not isinstance(value, str) or not value.strip() or len(value) > 1000:
                    raise ValueError("invalid localized text")
                if field == "docs":
                    target = (ROOT / value).resolve()
                    if not value.startswith("docs/") or not target.is_relative_to(ROOT / "docs"):
                        raise ValueError("documentation path must stay in docs")
                    if target.suffix != ".md" or not target.is_file():
                        raise ValueError("documentation target does not exist")
        entries.append(item)
    if not entries:
        raise ValueError("catalog is empty")
    return entries


def render_card(item: dict, strings: dict) -> str:
    def esc(value):
        return html.escape(value, quote=True)

    bits = [f'<article class="card" data-id="{esc(item["id"])}"><div class="tags">']
    bits.append(f'<span class="tag">{esc(strings["topics"][item["topic"]])}</span>')
    bits.append(f'<span class="tag stage">{esc(strings["stages"][item["stage"]])}</span></div>')
    bits.append(f'<h3>{esc(item["title"]["en"])}</h3><p class="id">{esc(item["id"])}</p>')
    bits.append(f'<p class="summary">{esc(item["summary"]["en"])}</p>')
    for key, field in [("question", "question"), ("next", "next_step")]:
        bits.append(f'<div class="detail"><p class="label">{esc(strings[key])}</p>')
        bits.append(f"<p>{esc(item[field]['en'])}</p></div>")
    bits.append(f'<p class="evidence">{esc(strings["stage_details"][item["stage"]])}</p>')
    bits.append(f'<a class="read" href="entries/{esc(item["id"])}/">')
    bits.append(f"{esc(strings['read'])} →</a></article>")
    return "".join(bits)


def render_detail(item: dict, strings: dict) -> str:
    values = {key: html.escape(value) for key, value in strings.items() if isinstance(value, str)}
    sections = []
    for field, label in [
        ("question", "question"),
        ("method", "method"),
        ("public_evidence", "public_evidence"),
        ("stop_condition", "stop_condition"),
        ("next_step", "next"),
    ]:
        value = item.get(field, {"en": strings["unspecified"]})["en"]
        sections.append(
            f'<section class="entry-section"><h2 data-i18n="{label}">'
            f'{html.escape(strings[label])}</h2><p data-entry-field="{field}">'
            f"{html.escape(value)}</p></section>"
        )
    values.update(
        entry_id=item["id"],
        entry_title=html.escape(item["title"]["en"]),
        entry_summary=html.escape(item["summary"]["en"]),
        sections="".join(sections),
        entry_stage=html.escape(strings["stages"][item["stage"]]),
        entry_evidence=html.escape(strings["stage_details"][item["stage"]]),
        entry_docs=html.escape(REPOSITORY + "/blob/main/" + item["docs"]["en"]),
    )
    return Template((ROOT / "site/detail.html").read_text(encoding="utf-8")).substitute(values)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=ROOT / "catalog")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        output = args.output.resolve()
        if output.is_relative_to(ROOT):
            raise ValueError("output must be outside the source checkout")
        entries = load_entries(args.catalog)
        locales = json.loads((ROOT / "site/locales.json").read_text(encoding="utf-8"))
        strings = locales["en"]
        values = {
            key: html.escape(value) for key, value in strings.items() if isinstance(value, str)
        }
        values.update(
            count=str(len(entries)), cards="".join(render_card(e, strings) for e in entries)
        )
        content = Template((ROOT / "site/index.html").read_text(encoding="utf-8")).substitute(
            values
        )
        output.mkdir(parents=True, exist_ok=False)
        (output / "index.html").write_text(content, encoding="utf-8")
        for item in entries:
            target = output / "entries" / item["id"]
            target.mkdir(parents=True)
            (target / "index.html").write_text(render_detail(item, strings), encoding="utf-8")
        data = {
            "schema": "random-strategies.catalog.v1",
            "repository": REPOSITORY,
            "entries": entries,
        }
        (output / "catalog.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        for name in ["styles.css", "app.js", "catalog-core.mjs", "locales.json", "theme.js"]:
            shutil.copyfile(ROOT / "site" / name, output / name)
        (output / ".nojekyll").touch()
    except (ValueError, OSError, TypeError) as error:
        parser.exit(2, f"catalog: {error}\n")
    print(json.dumps({"status": "built", "entries": len(entries)}))


if __name__ == "__main__":
    main()
