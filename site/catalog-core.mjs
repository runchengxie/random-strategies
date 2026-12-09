export function normalizeLocale(value) {
  return value === "zh-CN" ? "zh-CN" : "en";
}

export function localized(value, locale) {
  return value[normalizeLocale(locale)] || value.en;
}

export function filterEntries(entries, {topic = "", stage = "", query = ""} = {}) {
  const search = query.trim().toLowerCase();
  return entries.filter((entry) => {
    const searchable = [entry.id, ...[entry.title, entry.summary, entry.question].flatMap(Object.values)]
      .join(" ").toLowerCase();
    return (!topic || entry.topic === topic) && (!stage || entry.stage === stage) &&
      (!search || searchable.includes(search));
  });
}
