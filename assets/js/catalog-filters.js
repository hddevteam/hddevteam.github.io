(() => {
  const panel = document.getElementById("filter-panel");
  const form = document.getElementById("project-filters");
  const results = document.getElementById("filter-results");
  if (!panel || !form || !results) return;

  const cards = Array.from(document.querySelectorAll(".product-card"));
  const sections = Array.from(document.querySelectorAll("[data-category-section]"));
  const controls = {
    form: document.getElementById("filter-form"),
    platform: document.getElementById("filter-platform"),
    source: document.getElementById("filter-source"),
    readiness: document.getElementById("filter-readiness"),
  };

  const applyFilters = () => {
    const selected = Object.fromEntries(
      Object.entries(controls).map(([key, control]) => [key, control ? control.value : ""]),
    );
    let visibleCount = 0;

    cards.forEach((card) => {
      const platforms = (card.dataset.platforms || "").split(",");
      const visible =
        (!selected.form || card.dataset.projectForm === selected.form) &&
        (!selected.platform || platforms.includes(selected.platform)) &&
        (!selected.source || card.dataset.sourceStatus === selected.source) &&
        (!selected.readiness || card.dataset.readiness === selected.readiness);
      card.hidden = !visible;
      if (visible) visibleCount += 1;
    });

    sections.forEach((section) => {
      section.hidden = !section.querySelector(".product-card:not([hidden])");
    });

    const template = results.dataset.template || "{visible} / {total}";
    results.textContent = template
      .replace("{visible}", String(visibleCount))
      .replace("{total}", String(cards.length));
  };

  panel.hidden = false;
  form.hidden = false;
  results.hidden = false;
  form.addEventListener("change", applyFilters);
  form.addEventListener("reset", () => window.setTimeout(applyFilters, 0));
  applyFilters();
})();
