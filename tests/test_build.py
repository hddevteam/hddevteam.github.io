import copy
import re
import subprocess
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree

from scripts.build_site import build_site, load_catalog, render_page
from scripts.check_site import check_site
from scripts.validate_catalog import project_display_groups


ROOT = Path(__file__).resolve().parents[1]


class SiteBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog(ROOT / "data" / "projects.json")

    def test_each_record_is_in_both_static_pages(self):
        zh_page = render_page(self.catalog, "zh-Hans")
        en_page = render_page(self.catalog, "en")

        for project in self.catalog["projects"]:
            marker = f'data-project-id="{project["id"]}"'
            with self.subTest(project=project["id"]):
                self.assertIn(marker, zh_page)
                self.assertIn(marker, en_page)

    def test_generated_content_is_escaped(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["projects"][0]["name"]["en"] = '<img src=x onerror="alert(1)">'
        catalog["projects"][0]["summary"]["en"] = "<script>alert('unsafe')</script>"

        page = render_page(catalog, "en")

        self.assertIn("&lt;img src=x onerror=&quot;alert(1)&quot;&gt;", page)
        self.assertIn("&lt;script&gt;alert(&#x27;unsafe&#x27;)&lt;/script&gt;", page)
        self.assertNotIn('<script>alert(\'unsafe\')</script>', page)

    def test_each_card_has_trial_and_feedback_actions(self):
        page = render_page(self.catalog, "en")

        for project in self.catalog["projects"]:
            start = page.index(f'data-project-id="{project["id"]}"')
            end = page.index("</article>", start)
            card = page[start:end]
            with self.subTest(project=project["id"]):
                self.assertIn('data-primary="true"', card)
                self.assertIn('class="feedback-link"', card)

    def test_locale_pages_have_matching_hreflang(self):
        zh_page = render_page(self.catalog, "zh-Hans")
        en_page = render_page(self.catalog, "en")

        self.assertIn('hreflang="zh-Hans" href="https://hddevteam.github.io/"', zh_page)
        self.assertIn('hreflang="en" href="https://hddevteam.github.io/en/"', zh_page)
        self.assertIn('hreflang="zh-Hans" href="https://hddevteam.github.io/"', en_page)
        self.assertIn('hreflang="en" href="https://hddevteam.github.io/en/"', en_page)

    def test_canonical_urls_use_the_hddevteam_root(self):
        zh_page = render_page(self.catalog, "zh-Hans")
        en_page = render_page(self.catalog, "en")

        self.assertIn('<link rel="canonical" href="https://hddevteam.github.io/">', zh_page)
        self.assertIn('<link rel="canonical" href="https://hddevteam.github.io/en/">', en_page)

    def test_brand_and_language_navigation_stay_on_the_current_site_origin(self):
        zh_page = render_page(self.catalog, "zh-Hans")
        en_page = render_page(self.catalog, "en")

        self.assertIn('class="site-brand" href="/"', zh_page)
        self.assertIn('class="site-brand" href="/en/"', en_page)
        for page in (zh_page, en_page):
            self.assertIn('lang="zh-Hans" href="/"', page)
            self.assertIn('lang="en" href="/en/"', page)
        self.assertIn('<a href="/en/">English</a>', zh_page)
        self.assertIn('<a href="/">简体中文</a>', en_page)

    def test_pages_reference_a_local_favicon(self):
        for locale in ("zh-Hans", "en"):
            page = render_page(self.catalog, locale)
            with self.subTest(locale=locale):
                self.assertIn('<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">', page)
                self.assertTrue((ROOT / "assets" / "favicon.svg").is_file())

    def test_build_cli_runs_from_the_repository_root(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_site.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((ROOT / "index.html").exists())

    def test_generated_cards_use_platform_groups_and_a_separate_vscode_category(self):
        page = render_page(self.catalog, "en")

        for project in self.catalog["projects"]:
            expected_groups = project_display_groups(project)
            project_cards = re.findall(
                rf'<article class="product-card"[^>]*data-project-id="{re.escape(project["id"])}"[^>]*>',
                page,
            )
            with self.subTest(project=project["id"]):
                actual_groups = {
                    re.search(r'data-platform-group="([^"]+)"', card).group(1)
                    for card in project_cards
                }
                self.assertEqual(actual_groups, expected_groups)
                self.assertTrue(all(f'data-project-form="{project["project_form"]}"' in card for card in project_cards))
                self.assertTrue(all(f'data-platforms="{",".join(project["platforms"])}"' in card for card in project_cards))
                self.assertTrue(all(f'data-source-status="{project["source_status"]}"' in card for card in project_cards))
                self.assertTrue(all(f'data-readiness="{project["readiness"]}"' in card for card in project_cards))

        card_ids = re.findall(r'<article class="product-card" id="([^"]+)"', page)
        self.assertEqual(len(card_ids), len(set(card_ids)))

    def test_filter_controls_have_accessible_labels(self):
        for locale in ("zh-Hans", "en"):
            page = render_page(self.catalog, locale)
            with self.subTest(locale=locale):
                for control_id in ("filter-form", "filter-platform", "filter-source", "filter-readiness"):
                    self.assertIn(f'<label for="{control_id}">', page)
                    self.assertIn(f'<select id="{control_id}"', page)
                self.assertIn('aria-live="polite"', page)
                self.assertIn('type="reset"', page)

    def test_filter_label_and_select_are_one_grid_item(self):
        page = render_page(self.catalog, "en")

        self.assertEqual(page.count('<div class="filter-field">'), 4)
        for control_id in ("filter-form", "filter-platform", "filter-source", "filter-readiness"):
            self.assertIn(f'<div class="filter-field"><label for="{control_id}">', page)

    def test_filter_panel_stays_hidden_without_its_script(self):
        for locale in ("zh-Hans", "en"):
            with self.subTest(locale=locale):
                self.assertIn('<div class="filter-panel" id="filter-panel" hidden>', render_page(self.catalog, locale))

    def test_filter_selects_omit_unused_source_status_values(self):
        for locale in ("zh-Hans", "en"):
            with self.subTest(locale=locale):
                page = render_page(self.catalog, locale)
                self.assertNotIn('<option value="not_applicable">', page)

    def test_pages_use_first_person_value_driven_voice(self):
        zh_page = render_page(self.catalog, "zh-Hans")
        en_page = render_page(self.catalog, "en")

        self.assertIn("把繁琐交给工具，把精力留给生活与创作", zh_page)
        self.assertIn("需要帮助？", zh_page)
        for discouraged_phrase in (
            "联系开发者",
            "许可证未确认",
            "未能确认正式许可证",
            "独立开发的应用",
            "探索独立应用",
            "需要 Node.js",
            "需要使用 Visual Studio",
            "需安装 Poppler",
        ):
            self.assertNotIn(discouraged_phrase, zh_page)

        self.assertIn("Less friction in your day, more flow in what matters", en_page)
        self.assertIn("Need a hand?", en_page)
        for discouraged_phrase in (
            "Contact the developer",
            "license unverified",
            "license could not be verified",
            "independently built apps",
            "independent apps",
            "requires Node.js",
            "require Poppler",
        ):
            self.assertNotIn(discouraged_phrase, en_page)

    def test_web_section_promotes_live_demo_over_extension_download(self):
        zh_page = render_page(self.catalog, "zh-Hans")
        browser_start = zh_page.index('id="project-smart-form-filler-browser"')
        browser_card = zh_page[browser_start:zh_page.index("</article>", browser_start)]
        web_start = zh_page.index('id="project-smart-form-filler-web"')
        web_card = zh_page[web_start:zh_page.index("</article>", web_start)]

        self.assertIn('data-kind="repository" data-primary="true"', browser_card)
        self.assertIn('data-kind="demo" data-primary="true"', web_card)

    def test_every_project_includes_structured_mailto_for_inbox_automation(self):
        for project in self.catalog["projects"]:
            with self.subTest(project=project["id"]):
                mailto_actions = []
                for fb in project["feedback_actions"]:
                    urls = fb.get("url_by_locale") or {"zh": fb.get("url", ""), "en": fb.get("url", "")}
                    if all(url.startswith("mailto:") and "subject=%5B" in url for url in urls.values()):
                        mailto_actions.append(fb)
                self.assertTrue(mailto_actions, f"{project['id']} should include a subject-tagged mailto link")

    def test_featured_and_archived_sections_and_social_metadata(self):
        build_site(ROOT)
        for locale in ("zh-Hans", "en"):
            page = render_page(self.catalog, locale)
            with self.subTest(locale=locale):
                self.assertIn('id="featured"', page)
                self.assertIn('id="featured-scriptpace"', page)
                self.assertIn('id="archived-details"', page)
                self.assertIn('property="og:image"', page)
                self.assertIn('name="twitter:card"', page)
                self.assertIn('type="application/ld+json"', page)
                self.assertNotIn('<ul class="metadata-list">', page)
        widget_path = ROOT / "assets" / "js" / "cross-promo.js"
        self.assertTrue(widget_path.is_file())
        widget_source = widget_path.read_text(encoding="utf-8")
        self.assertNotIn("attachShadow", widget_source)
        self.assertNotIn("?from=", widget_source)
        self.assertIn("https://scriptpace.github.io/", widget_source)

    def test_card_feedback_groups_are_not_repeated_navigation_landmarks(self):
        page = render_page(self.catalog, "en")
        expected_placements = sum(
            len(project_display_groups(project))
            for project in self.catalog["projects"]
        )

        self.assertNotIn('<nav class="feedback-actions"', page)
        self.assertEqual(page.count('<div class="feedback-actions">'), expected_placements)

    def test_support_destinations_follow_the_page_locale(self):
        zh_page = render_page(self.catalog, "zh-Hans")
        en_page = render_page(self.catalog, "en")
        expected = {
            "scriptpace": ("https://scriptpace.github.io/zh-hans/support.html", "https://scriptpace.github.io/en/support.html"),
            "displaypreset": ("https://displayset.github.io/zh-hans-support.html", "https://displayset.github.io/support.html"),
            "smart-photo-sync": ("https://hddevteam.github.io/pentaxPhotoSync81/#contact-zh", "https://hddevteam.github.io/pentaxPhotoSync81/#contact-en"),
        }

        for project_id, (zh_url, en_url) in expected.items():
            with self.subTest(project=project_id):
                self.assertIn(zh_url, zh_page)
                self.assertIn(en_url, en_page)

    def test_uwp_license_uses_the_upstream_license_identifier(self):
        project = next(item for item in self.catalog["projects"] if item["id"] == "server-monitor-uwp")
        evidence_urls = {item["url"] for item in project["evidence"]}

        self.assertEqual(project["license"], "LGPL-2.1")
        self.assertIn("https://github.com/hddevteam/ServerMonitor-for-UWP/blob/master/LICENSE", evidence_urls)

    def test_platform_groups_have_static_sections(self):
        page = render_page(self.catalog, "en")

        used_groups = {
            group
            for project in self.catalog["projects"]
            for group in project_display_groups(project)
        }
        for group in used_groups:
            self.assertIn(f'data-platform-section="{group}"', page)

    def test_sitemap_contains_only_canonical_locale_pages(self):
        build_site(ROOT)
        sitemap = ElementTree.parse(ROOT / "sitemap.xml")
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locations = {
            node.text
            for node in sitemap.findall("sm:url/sm:loc", namespace)
        }

        self.assertEqual(
            locations,
            {"https://hddevteam.github.io/", "https://hddevteam.github.io/en/"},
        )

    def test_robots_allows_catalog_routes(self):
        build_site(ROOT)
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")

        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertIn("https://hddevteam.github.io/sitemap.xml", robots)

    def test_every_card_link_has_descriptive_text(self):
        issues = check_site(ROOT)

        self.assertFalse(any("empty link label" in issue.lower() for issue in issues))

    def test_site_checker_accepts_the_generated_site(self):
        self.assertEqual(check_site(ROOT), [])

    def test_site_checker_rejects_an_empty_link_label(self):
        page_path = ROOT / "en" / "index.html"
        original = page_path.read_text(encoding="utf-8")
        try:
            page_path.write_text(original.replace(
                '<a class="site-brand" href="/en/">HDDevTeam</a>',
                '<a class="site-brand" href="/en/"></a>',
                1,
            ), encoding="utf-8")

            issues = check_site(ROOT)
        finally:
            page_path.write_text(original, encoding="utf-8")

        self.assertTrue(any("empty link" in issue.lower() for issue in issues))

    def test_brand_displays_as_hddevteam_and_reviews_highlight_quotes_with_author(self):
        build_site(ROOT)
        for locale in ("zh-Hans", "en"):
            page = render_page(self.catalog, locale)
            with self.subTest(locale=locale):
                self.assertIn("HDDevTeam", page)
                self.assertNotIn("HD Dev Team", page)
                self.assertNotIn("真实用户好评", page)
                self.assertNotIn("What users love", page)
                self.assertIn('<span class="product-review__author">回忆vvk</span>', page)
                self.assertIn("<blockquote><p>“", page)
        widget_source = (ROOT / "assets" / "js" / "cross-promo.js").read_text(encoding="utf-8")
        self.assertIn("HDDevTeam", widget_source)
        self.assertNotIn("HD Dev Team", widget_source)


if __name__ == "__main__":
    unittest.main()
