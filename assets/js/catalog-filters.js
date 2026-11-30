(() => {
  const panel = document.getElementById("filter-panel");
  const toggle = document.getElementById("filter-toggle");
  const form = document.getElementById("project-filters");
  const results = document.getElementById("filter-results");
  const archivedDetails = document.getElementById("archived-details");
  if (!panel || !form || !results) return;

  const cards = Array.from(document.querySelectorAll(".product-card[data-project-id]"));
  const sections = Array.from(document.querySelectorAll("[data-platform-section]"));
  const totalProjectIds = new Set(cards.map((card) => card.dataset.projectId));
  const controls = {
    form: document.getElementById("filter-form"),
    platform: document.getElementById("filter-platform"),
    source: document.getElementById("filter-source"),
    readiness: document.getElementById("filter-readiness"),
  };

  const setExpanded = (expanded) => {
    form.hidden = !expanded;
    if (toggle) toggle.setAttribute("aria-expanded", String(expanded));
  };

  const applyFilters = () => {
    const selected = Object.fromEntries(
      Object.entries(controls).map(([key, control]) => [key, control ? control.value : ""]),
    );
    const hasActiveFilter = Object.values(selected).some(Boolean);
    const visibleProjectIds = new Set();

    cards.forEach((card) => {
      const visible =
        (!selected.form || card.dataset.projectForm === selected.form) &&
        (!selected.platform || card.dataset.platformGroup === selected.platform) &&
        (!selected.source || card.dataset.sourceStatus === selected.source) &&
        (!selected.readiness || card.dataset.readiness === selected.readiness);
      card.hidden = !visible;
      if (visible) visibleProjectIds.add(card.dataset.projectId);
    });

    sections.forEach((section) => {
      const hasVisibleCards = Boolean(section.querySelector(".product-card:not([hidden])"));
      section.hidden = !hasVisibleCards;
      if (section.dataset.platformSection === "archived" && archivedDetails && hasActiveFilter && hasVisibleCards) {
        archivedDetails.open = true;
      }
    });

    const template = results.dataset.template || "{visible} / {total}";
    results.textContent = template
      .replace("{visible}", String(visibleProjectIds.size))
      .replace("{total}", String(totalProjectIds.size));
  };

  const applyUrlParams = () => {
    const params = new URLSearchParams(window.location.search);
    const platformParam = params.get("platform");
    if (platformParam && controls.platform && Array.from(controls.platform.options).some((opt) => opt.value === platformParam)) {
      controls.platform.value = platformParam;
      setExpanded(true);
    }
    const openArchived = () => {
      if (archivedDetails && window.location.hash && archivedDetails.querySelector(window.location.hash)) {
        archivedDetails.open = true;
      }
    };
    openArchived();
    window.addEventListener("hashchange", openArchived);
  };

  panel.hidden = false;
  results.hidden = false;
  if (toggle) {
    toggle.addEventListener("click", () => setExpanded(form.hidden));
  } else {
    setExpanded(true);
  }
  applyUrlParams();
  form.addEventListener("change", applyFilters);
  form.addEventListener("reset", () => window.setTimeout(applyFilters, 0));
  applyFilters();
})();
