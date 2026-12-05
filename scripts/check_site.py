"""Check generated pages and crawl files for structural site defects."""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

try:
    from .build_site import SITE_ROOT, load_catalog, sitemap_urls
    from .validate_catalog import project_display_groups
except ImportError:
    from build_site import SITE_ROOT, load_catalog, sitemap_urls
    from validate_catalog import project_display_groups


LOCALES = {
    "zh-Hans": ("index.html", f"{SITE_ROOT}/"),
    "en": ("en/index.html", f"{SITE_ROOT}/en/"),
}
SITEMAP_NAMESPACE = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.title = ""
        self.description = ""
        self.canonical = ""
        self.alternates: dict[str, str] = {}
        self.ids: list[str] = []
        self.project_cards: list[tuple[str, str, str]] = []
        self.references: list[str] = []
        self.anchor_labels: list[str] = []
        self._inside_title = False
        self._title_parts: list[str] = []
        self._current_anchor: list[str] | None = None
        self._anchor_aria_label = ""
        self._anchor_alt_parts: list[str] = []
        self._ignored_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if tag == "html":
            self.lang = values.get("lang", "")
        if tag == "title":
            self._inside_title = True
        if values.get("id"):
            self.ids.append(values["id"])
        if tag == "article" and values.get("data-project-id"):
            self.project_cards.append((
                values.get("id", ""),
                values["data-project-id"],
                values.get("data-platform-group", ""),
            ))
        if tag == "meta" and values.get("name") == "description":
            self.description = values.get("content", "")
        if tag == "link":
            href = values.get("href")
            rel = values.get("rel", "").split()
            if href:
                self.references.append(href)
            if "canonical" in rel:
                self.canonical = href
            if "alternate" in rel and values.get("hreflang"):
                self.alternates[values["hreflang"]] = href
        if tag == "script" and values.get("src"):
            self.references.append(values["src"])
        if tag == "img" and values.get("src"):
            self.references.append(values["src"])
        if tag == "a":
            self._current_anchor = []
            self._anchor_aria_label = values.get("aria-label", "")
            self._anchor_alt_parts = []
            self._ignored_depth = 0
            if values.get("href"):
                self.references.append(values["href"])
        if tag == "img" and self._current_anchor is not None and values.get("alt"):
            self._anchor_alt_parts.append(values["alt"])
        if self._current_anchor is not None and values.get("aria-hidden", "").lower() == "true":
            self._ignored_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._inside_title = False
            self.title = " ".join(self._title_parts).strip()
        if tag == "a" and self._current_anchor is not None:
            visible_text = " ".join(self._current_anchor).strip()
            accessible_name = self._anchor_aria_label or visible_text or " ".join(self._anchor_alt_parts).strip()
            self.anchor_labels.append(accessible_name)
            self._current_anchor = None
            self._anchor_aria_label = ""
            self._anchor_alt_parts = []
            self._ignored_depth = 0
        elif self._current_anchor is not None and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._inside_title:
            self._title_parts.append(data)
        if self._current_anchor is not None and self._ignored_depth == 0:
            self._current_anchor.append(data)


def _check_local_reference(root: Path, reference: str, errors: list[str], locale: str) -> None:
    parsed = urlparse(reference)
    if parsed.scheme in {"mailto", "tel"}:
        return
    if parsed.scheme and parsed.netloc:
        if parsed.netloc != "hddevteam.github.io":
            if parsed.scheme != "https":
                errors.append(f"{locale}: non-HTTPS external route {reference}")
            return
        path = parsed.path
        if path not in {"", "/", "/en/"} and not path.startswith("/assets/"):
            # Other Pages sites share this host but are deployed independently.
            return
    elif reference.startswith("/"):
        path = parsed.path
    elif reference.startswith("#"):
        return
    else:
        errors.append(f"{locale}: relative local route must start with / or #: {reference}")
        return

    if not path or path == "/":
        local_path = root / "index.html"
    elif path.endswith("/"):
        local_path = root / path.lstrip("/") / "index.html"
    else:
        local_path = root / path.lstrip("/")
    if not local_path.is_file():
        errors.append(f"{locale}: missing local route {reference} -> {local_path.relative_to(root)}")


def check_site(root: Path) -> list[str]:
    """Return structural validation issues for a generated site tree."""
    root = Path(root)
    errors: list[str] = []
    try:
        catalog = load_catalog(root / "data" / "projects.json")
    except (OSError, ValueError) as error:
        return [str(error)]
    expected_ids = {project["id"] for project in catalog["projects"]}
    expected_groups = {
        project["id"]: project_display_groups(project)
        for project in catalog["projects"]
    }
    expected_card_count = sum(len(groups) for groups in expected_groups.values())
    expected_routes = set(sitemap_urls(catalog))

    for locale, (relative_path, canonical) in LOCALES.items():
        page_path = root / relative_path
        if not page_path.is_file():
            errors.append(f"{locale}: missing page {relative_path}")
            continue
        parser = _PageParser()
        try:
            parser.feed(page_path.read_text(encoding="utf-8"))
        except OSError as error:
            errors.append(f"{locale}: could not read page: {error}")
            continue

        if parser.lang != locale:
            errors.append(f"{locale}: html lang must be {locale!r}, got {parser.lang!r}")
        if not parser.title:
            errors.append(f"{locale}: page title is required")
        if not parser.description:
            errors.append(f"{locale}: meta description is required")
        if parser.canonical != canonical:
            errors.append(f"{locale}: canonical URL must be {canonical}")
        if parser.alternates.get("zh-Hans") != f"{SITE_ROOT}/":
            errors.append(f"{locale}: Simplified Chinese hreflang route is missing or incorrect")
        if parser.alternates.get("en") != f"{SITE_ROOT}/en/":
            errors.append(f"{locale}: English hreflang route is missing or incorrect")

        if len(parser.ids) != len(set(parser.ids)):
            errors.append(f"{locale}: duplicate HTML id found")
        placement_keys = [(project_id, group) for _, project_id, group in parser.project_cards]
        if len(placement_keys) != len(set(placement_keys)):
            errors.append(f"{locale}: duplicate product platform placement found")
        actual_groups: dict[str, set[str]] = {}
        for _, project_id, group in parser.project_cards:
            actual_groups.setdefault(project_id, set()).add(group)
        if actual_groups != expected_groups:
            errors.append(f"{locale}: product platform placements do not match the catalog")
        if len(parser.project_cards) != expected_card_count:
            errors.append(f"{locale}: platform card count does not match the catalog")
        for label in parser.anchor_labels:
            if not label.strip():
                errors.append(f"{locale}: empty link label found")
        for reference in parser.references:
            _check_local_reference(root, reference, errors, locale)

    robots_path = root / "robots.txt"
    if not robots_path.is_file():
        errors.append("robots.txt is missing")
    else:
        robots = robots_path.read_text(encoding="utf-8")
        if "User-agent: *" not in robots or "Allow: /" not in robots:
            errors.append("robots.txt must allow the public catalog routes")
        if "https://hddevteam.github.io/sitemap.xml" not in robots:
            errors.append("robots.txt must reference the canonical sitemap")

    sitemap_path = root / "sitemap.xml"
    if not sitemap_path.is_file():
        errors.append("sitemap.xml is missing")
    else:
        try:
            sitemap = ElementTree.parse(sitemap_path)
            locations = {
                node.text
                for node in sitemap.findall("sm:url/sm:loc", SITEMAP_NAMESPACE)
            }
            if locations != expected_routes:
                errors.append("sitemap.xml must contain the canonical portfolio routes and listed product pages")
        except ElementTree.ParseError as error:
            errors.append(f"sitemap.xml is invalid: {error}")

    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = check_site(root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"Site check failed: {len(errors)} issue(s)")
        return 1
    catalog = load_catalog(root / "data" / "projects.json")
    product_count = len(catalog["projects"])
    placement_count = sum(
        len(project_display_groups(project))
        for project in catalog["projects"]
    )
    print(
        f"Site check passed: {len(LOCALES)} locales, {product_count} products "
        f"across {placement_count} catalog placements"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
