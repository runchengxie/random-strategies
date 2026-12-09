"use strict";
(() => {
  const normalize = (value) => value === "dark" || value === "light" ? value : "system";
  const apply = (value) => {
    const choice = normalize(value);
    if (typeof document !== "undefined") {
      if (choice === "system") document.documentElement.removeAttribute("data-theme");
      else document.documentElement.dataset.theme = choice;
    }
    return choice;
  };
  globalThis.CatalogTheme = {normalize, apply};
  if (typeof document === "undefined") return;
  let choice = "system";
  try { choice = normalize(localStorage.getItem("catalog-theme")); } catch {}
  apply(choice);
  document.addEventListener("DOMContentLoaded", () => {
    const control = document.getElementById("theme");
    if (!control) return;
    control.value = choice;
    control.addEventListener("change", () => {
      choice = apply(control.value);
      try { localStorage.setItem("catalog-theme", choice); } catch {}
    });
  });
})();
