"use strict";
import {filterEntries, localized, normalizeLocale} from "./catalog-core.mjs";
(async () => {
  const node = (id) => document.getElementById(id);
  try {
    const [catalog, locales] = await Promise.all(["catalog.json", "locales.json"].map(async (path) => {
      const response = await fetch((document.body.dataset.root || "") + path);
      if (!response.ok) throw new Error("Catalog unavailable");
      return response.json();
    }));
    let locale = "en";
    try { locale = normalizeLocale(localStorage.getItem("catalog-locale")); } catch {}
    const text = (value) => localized(value, locale);
    const make = (tag, className, value) => {
      const element = document.createElement(tag);
      if (className) element.className = className;
      if (value !== undefined) element.textContent = value;
      return element;
    };
    const options = (id, labels) => {
      const selected = node(id).value;
      node(id).replaceChildren(new Option(locales[locale].all, ""),
        ...Object.entries(labels).map(([value, label]) => new Option(label, value)));
      node(id).value = selected;
    };
    function render() {
      const strings = locales[locale];
      document.documentElement.lang = locale;
      document.querySelectorAll("[data-i18n]").forEach((element) => {
        element.textContent = strings[element.dataset.i18n] || locales.en[element.dataset.i18n];
      });
      for (const option of node("theme").options) option.textContent = strings["theme_" + option.value];
      node("language").textContent = locale === "en" ? "简体中文" : "English";
      node("guide").href = catalog.repository + "/blob/main/docs/research" + (locale === "zh-CN" ? ".zh-CN" : "") + ".md";
      if (document.body.dataset.entryId) {
        const entry = catalog.entries.find((item) => item.id === document.body.dataset.entryId);
        if (!entry) throw new Error("Entry unavailable");
        document.querySelectorAll("[data-entry-field]").forEach((element) => {
          element.textContent = text(entry[element.dataset.entryField] || {en: strings.unspecified});
        });
        document.title = text(entry.title) + " · Random Strategies";
        node("entry-stage").textContent = strings.stages[entry.stage];
        node("entry-evidence").textContent = strings.stage_details[entry.stage];
        node("entry-docs").href = catalog.repository + "/blob/main/" + text(entry.docs);
        return;
      }
      options("topic", strings.topics); options("stage", strings.stages);
      const entries = filterEntries(catalog.entries, {
        topic: node("topic").value, stage: node("stage").value, query: node("query").value
      });
      node("cards").replaceChildren(...entries.map((entry) => {
        const card = make("article", "card"); card.dataset.id = entry.id;
        const tags = make("div", "tags");
        tags.append(make("span", "tag", strings.topics[entry.topic]), make("span", "tag stage", strings.stages[entry.stage]));
        card.append(tags, make("h3", "", text(entry.title)), make("p", "id", entry.id), make("p", "summary", text(entry.summary)));
        for (const [key, field] of [["question", entry.question], ["next", entry.next_step]]) {
          const section = make("div", "detail"); section.append(make("p", "label", strings[key]), make("p", "", text(field))); card.append(section);
        }
        card.append(make("p", "evidence", strings.stage_details[entry.stage]));
        const link = make("a", "read", strings.read + " →"); link.href = "entries/" + entry.id + "/"; card.append(link);
        return card;
      }));
      node("count").textContent = `${entries.length} ${strings.entries}`;
      node("notice").hidden = entries.length !== 0;
      node("notice").textContent = entries.length ? "" : strings.empty;
    }
    for (const id of ["query", "topic", "stage"]) { if (node(id)) { node(id).disabled = false; node(id).addEventListener("input", render); } }
    node("language").addEventListener("click", () => {
      locale = locale === "en" ? "zh-CN" : "en";
      try { localStorage.setItem("catalog-locale", locale); } catch {}
      render();
    });
    render();
  } catch {
    node("notice").hidden = false;
    node("notice").textContent = node("notice").dataset.fallback;
  }
})();
