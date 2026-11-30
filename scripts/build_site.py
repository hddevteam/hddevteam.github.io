"""Build crawlable Simplified Chinese and English catalog pages."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

try:
    from .validate_catalog import PLATFORM_GROUPS, PLATFORM_TO_GROUP, project_display_groups, validate_catalog
except ImportError:
    from validate_catalog import PLATFORM_GROUPS, PLATFORM_TO_GROUP, project_display_groups, validate_catalog


SITE_ROOT = "https://hddevteam.github.io"
TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "templates" / "page.html"

COPY = {
    "zh-Hans": {
        "lang": "zh-Hans",
        "title": "HD Dev Team｜让创作、日常记录与效率更顺手的应用与工具",
        "description": "探索我们为 iPhone、Android、Mac、Apple Watch、VS Code 与浏览器打造的实用 App 与效率工具——专注解决创作录制、家庭记录与日常办公中的真实痛点。",
        "skip_link": "跳到主要内容",
        "language_nav_label": "语言",
        "hero_kicker": "iPhone · iPad · Apple Watch · Mac · Android · VS Code",
        "hero_heading": "把繁琐交给工具，把精力留给生活与创作",
        "hero_summary": "从不卡壳的语音跟随提词录制、抬腕即记的手表录音，到陪伴全家的成长健康记录与编辑器效率插件——这里每一款产品，都源于我们想把日常小事做得更省心的初衷。挑一款适合你设备的试试看。",
        "hero_illustration_alt": "在办公、旅途与居家日常中，用手机、电脑和手表轻松完成创作与记录。",
        "browse_label": "挑选适合你的应用",
        "catalog_kicker": "按设备与场景探索",
        "catalog_heading": "找到刚好能帮上忙的那一款",
        "catalog_summary": "无论你常用 iPhone、Mac、Android 还是 VS Code，都可以直接在对应分类下找到趁手的工具，一键前往应用商店下载或在线体验。",
        "form_label": "形态",
        "platform_label": "支持设备",
        "source_label": "开源",
        "readiness_label": "上手方式",
        "try_label": "立即下载或体验",
        "feedback_label": "需要帮助？",
        "review_label": "真实用户好评",
        "review_source_label": "在商店查看评价",
        "filter_panel_heading": "快速找到你需要的工具",
        "filter_form_label": "产品形态",
        "filter_platform_label": "使用平台",
        "filter_source_label": "开源情况",
        "filter_readiness_label": "上手方式",
        "filter_all_label": "全部",
        "filter_reset_label": "重置筛选",
        "filter_results_template": "为你找到 {visible} 款产品（共 {total} 款）",
        "platform_group_labels": {
            "apple_mobile_watch": "iPhone、iPad 与 Apple Watch",
            "android": "Android 手机与平板",
            "macos": "Mac 桌面应用",
            "windows": "Windows 应用",
            "linux": "Linux",
            "vscode": "VS Code 效率扩展",
            "browser": "Chrome / Edge 浏览器扩展",
            "web": "Web 在线体验与自托管方案",
        },
        "form_labels": {
            "mobile_app": "移动应用",
            "desktop_app": "桌面应用",
            "vscode_extension": "VS Code 扩展",
            "browser_extension": "浏览器扩展",
            "web_app_demo": "Web 应用",
            "library_or_tool": "效率工具",
        },
        "platform_labels": {
            "ios": "iPhone",
            "ipados": "iPad",
            "watchos": "Apple Watch",
            "android": "Android",
            "macos": "macOS",
            "windows": "Windows",
            "linux": "Linux",
            "vscode": "VS Code",
            "browser": "Chrome / Edge",
            "web": "Web",
        },
        "readiness_labels": {
            "ready": "即装即用",
            "setup_required": "支持按需配置",
            "experimental": "抢先体验",
        },
        "source_status_labels": {
            "not_applicable": "不适用",
            "public_source_unlicensed": "代码公开参考",
        },
        "source_filter_labels": {
            "open_source": "开源项目",
            "public_source_unlicensed": "代码公开参考",
            "not_applicable": "不适用",
        },
        "open_source_prefix": "开源",
        "other_locale_url": "/en/",
        "other_locale_label": "English",
        "footer_copy": "感谢体验我们（HD Dev Team）用心打磨的每一款小工具。如果你在使用中有任何想法或新需求，欢迎随时通过卡片下方的入口告诉我们。",
    },
    "en": {
        "lang": "en",
        "title": "HD Dev Team | Thoughtful Apps & Tools for Everyday Work, Life & Creativity",
        "description": "Discover focused apps and productivity tools we build for iPhone, Android, Mac, Apple Watch, VS Code, and the web—designed to save you time in recording, family tracking, and daily workflows.",
        "skip_link": "Skip to main content",
        "language_nav_label": "Language",
        "hero_kicker": "iPhone · iPad · Apple Watch · Mac · Android · VS Code",
        "hero_heading": "Less friction in your day, more flow in what matters",
        "hero_summary": "From voice-following teleprompting and eyes-free Apple Watch recording to family trackers and one-click VS Code helpers—every app here is something we built to solve a real everyday headache. Pick your device and find your next favorite tool.",
        "hero_illustration_alt": "Using thoughtful apps on phones, a laptop, and a smartwatch at work, on the go, and at home.",
        "browse_label": "Find the right app for you",
        "catalog_kicker": "Explore by device",
        "catalog_heading": "Tools built around the devices you already use",
        "catalog_summary": "Whether you live on iPhone, Mac, Android, or inside VS Code, jump straight to your platform below to see what each app can do for you and grab it in seconds.",
        "form_label": "Format",
        "platform_label": "Works on",
        "source_label": "Open source",
        "readiness_label": "Getting started",
        "try_label": "Get started",
        "feedback_label": "Need a hand?",
        "review_label": "What users love",
        "review_source_label": "Read on the store",
        "filter_panel_heading": "Quickly narrow down what you need",
        "filter_form_label": "Format",
        "filter_platform_label": "Your platform",
        "filter_source_label": "Open source",
        "filter_readiness_label": "Getting started",
        "filter_all_label": "All",
        "filter_reset_label": "Reset",
        "filter_results_template": "Showing {visible} of {total} apps & tools",
        "platform_group_labels": {
            "apple_mobile_watch": "iPhone, iPad & Apple Watch",
            "android": "Android Phones & Tablets",
            "macos": "Mac Apps",
            "windows": "Windows Apps",
            "linux": "Linux",
            "vscode": "VS Code Productivity Extensions",
            "browser": "Chrome & Edge Extensions",
            "web": "Web Demos & Self-Hosted Apps",
        },
        "form_labels": {
            "mobile_app": "Mobile app",
            "desktop_app": "Desktop app",
            "vscode_extension": "VS Code extension",
            "browser_extension": "Browser extension",
            "web_app_demo": "Web app",
            "library_or_tool": "Utility",
        },
        "platform_labels": {
            "ios": "iPhone",
            "ipados": "iPad",
            "watchos": "Apple Watch",
            "android": "Android",
            "macos": "macOS",
            "windows": "Windows",
            "linux": "Linux",
            "vscode": "VS Code",
            "browser": "Chrome / Edge",
            "web": "Web",
        },
        "readiness_labels": {
            "ready": "Instant install",
            "setup_required": "Quick setup",
            "experimental": "Early preview",
        },
        "source_status_labels": {
            "not_applicable": "Not applicable",
            "public_source_unlicensed": "Source available",
        },
        "source_filter_labels": {
            "open_source": "Open source",
            "public_source_unlicensed": "Source available",
            "not_applicable": "Not applicable",
        },
        "open_source_prefix": "Open source",
        "other_locale_url": "/",
        "other_locale_label": "简体中文",
        "footer_copy": "Crafted with care by us at HD Dev Team. Have a feature wish or a question? Reach out anytime through the support link on any product card.",
    },
}


def _escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def _localized(value: dict, locale: str) -> str:
    return _escape(value["zh"] if locale == "zh-Hans" else value["en"])


def _render_action(action: dict, locale: str, *, feedback: bool = False) -> str:
    class_name = "feedback-link" if feedback else "product-action"
    primary_attr = " data-primary=\"true\"" if action.get("primary") is True else ""
    platforms_attr = ""
    if action.get("platforms"):
        platforms_attr = f' data-platforms="{_escape(",".join(action["platforms"]))}"'
    localized_urls = action.get("url_by_locale")
    url = localized_urls["zh" if locale == "zh-Hans" else "en"] if localized_urls else action["url"]
    target_attrs = "" if url.startswith("mailto:") else 'target="_blank" rel="noopener noreferrer"'
    return (
        f'<a class="{class_name}" href="{_escape(url)}" '
        f'data-kind="{_escape(action["kind"])}"{primary_attr}{platforms_attr} {target_attrs}>'
        f'{_localized(action["label"], locale)}<span aria-hidden="true">↗</span></a>'
    )


PLATFORM_STORE_KINDS = {"app_store", "google_play", "browser_store"}


def _action_is_available_in_group(action: dict, platform_group: str) -> bool:
    """Keep store links in the matching platform category."""
    if action.get("kind") not in PLATFORM_STORE_KINDS:
        return True
    return any(
        PLATFORM_TO_GROUP.get(platform) == platform_group
        for platform in action.get("platforms", [])
    )


def _select_group_actions(actions: list[dict], platform_group: str) -> list[dict]:
    """Promote the action matching the current section's platform when available."""
    available = [
        dict(action) for action in actions
        if _action_is_available_in_group(action, platform_group)
    ]
    if not available:
        return []
    matching_indexes = [
        index for index, action in enumerate(available)
        if action.get("platforms") and any(
            PLATFORM_TO_GROUP.get(platform) == platform_group
            for platform in action["platforms"]
        )
    ]
    if matching_indexes and not any(available[i].get("primary") is True for i in matching_indexes):
        promoted_index = matching_indexes[0]
        promoted = dict(available.pop(promoted_index), primary=True)
        return [promoted] + [dict(item, primary=False) for item in available]
    if not any(action.get("primary") is True for action in available):
        return [dict(action, primary=(index == 0)) for index, action in enumerate(available)]
    return available


def _render_review(project: dict, locale: str, copy: dict, platform_group: str) -> str:
    matching_reviews = [
        review for review in project.get("reviews", [])
        if any(PLATFORM_TO_GROUP.get(platform) == platform_group for platform in review["platforms"])
    ]
    if not matching_reviews:
        return ""
    review = matching_reviews[0]
    details = [review["source_label"]]
    if review.get("rating") is not None:
        details.append(f'{review["rating"]}★')
    details.append(review["published_at"])
    context_note = ""
    if review.get("context_note"):
        context_note = (
            f'<p class="product-review__context">'
            f'{_localized(review["context_note"], locale)}</p>'
        )
    return (
        f'<figure class="product-review" aria-label="{_escape(copy["review_label"])}">'
        f'<figcaption class="product-review__label">{_escape(copy["review_label"])} · '
        f'{_escape(" · ".join(details))}</figcaption>'
        f'<blockquote><p>{_escape(review["quote"])}</p></blockquote>'
        f'{context_note}'
        f'<a class="product-review__source" href="{_escape(review["source_url"])}" '
        'target="_blank" rel="noopener noreferrer">'
        f'{_escape(copy["review_source_label"])}<span aria-hidden="true">↗</span></a>'
        '</figure>'
    )


def _source_label(project: dict, copy: dict) -> str:
    source_status = project["source_status"]
    if source_status == "open_source":
        return f'{copy["open_source_prefix"]} · {_escape(project["license"])}'
    return _escape(copy["source_status_labels"][source_status])


def _render_project(project: dict, locale: str, copy: dict, platform_group: str) -> str:
    form = _escape(copy["form_labels"][project["project_form"]])
    platforms = "".join(
        f'<span class="chip">{_escape(copy["platform_labels"][platform])}</span>'
        for platform in project["platforms"]
    )
    source_metadata = ""
    if project["source_status"] != "not_public":
        source_metadata = (
            f'<li><span class="metadata-label">{_escape(copy["source_label"])}</span>'
            f'<span class="source-status source-status--{_escape(project["source_status"])}">'
            f'{_source_label(project, copy)}</span></li>'
        )
    metadata = (
        f'<li><span class="metadata-label">{_escape(copy["form_label"])}</span><span>{form}</span></li>'
        f'<li><span class="metadata-label">{_escape(copy["platform_label"])}</span><span class="chip-list">{platforms}</span></li>'
        f'{source_metadata}'
        f'<li><span class="metadata-label">{_escape(copy["readiness_label"])}</span>'
        f'<span class="readiness readiness--{_escape(project["readiness"])}">{_escape(copy["readiness_labels"][project["readiness"]])}</span></li>'
    )
    available_actions = _select_group_actions(project["actions"], platform_group)
    actions = "".join(_render_action(action, locale) for action in available_actions)
    feedback = "".join(_render_action(action, locale, feedback=True) for action in project["feedback_actions"])
    review = _render_review(project, locale, copy, platform_group)
    feedback_section = ""
    if feedback:
        feedback_section = (
            '<div class="feedback-actions">'
            f'<span class="feedback-actions__label">{_escape(copy["feedback_label"])}</span>{feedback}'
            '</div>'
        )
    return (
        f'<article class="product-card" id="project-{_escape(project["id"])}-{_escape(platform_group)}" '
        f'data-project-id="{_escape(project["id"])}" '
        f'data-platform-group="{_escape(platform_group)}" '
        f'data-project-form="{_escape(project["project_form"])}" '
        f'data-platforms="{_escape(",".join(project["platforms"]))}" '
        f'data-source-status="{_escape(project["source_status"])}" '
        f'data-readiness="{_escape(project["readiness"])}">'
        '<header class="product-card__header">'
        f'<img class="product-card__icon" src="{_escape(project["icon"])}" alt="" aria-hidden="true" width="56" height="56" loading="lazy" decoding="async">'
        f'<h4>{_localized(project["name"], locale)}</h4>'
        '</header>'
        f'<p class="product-card__summary">{_localized(project["summary"], locale)}</p>'
        f'{review}'
        f'<ul class="metadata-list">{metadata}</ul>'
        '<div class="product-card__actions">'
        f'<h4>{_escape(copy["try_label"])}</h4><div class="action-list">{actions}</div>'
        '</div>'
        f'{feedback_section}'
        '</article>'
    )


FORM_ORDER = [
    "mobile_app",
    "desktop_app",
    "vscode_extension",
    "browser_extension",
    "web_app_demo",
    "library_or_tool",
]
SOURCE_ORDER = ["open_source", "public_source_unlicensed", "not_applicable"]
READINESS_ORDER = ["ready", "setup_required", "experimental"]


def _render_select(control_id: str, label: str, options: list[tuple[str, str]], copy: dict) -> str:
    rendered_options = [f'<option value="">{_escape(copy["filter_all_label"])}</option>']
    rendered_options.extend(
        f'<option value="{_escape(value)}">{_escape(option_label)}</option>'
        for value, option_label in options
    )
    return (
        '<div class="filter-field">'
        f'<label for="{_escape(control_id)}">{_escape(label)}</label>'
        f'<select id="{_escape(control_id)}" name="{_escape(control_id)}">'
        + "".join(rendered_options)
        + "</select></div>"
    )


def _render_filter_panel(catalog: dict, copy: dict) -> str:
    projects = catalog["projects"]
    used_forms = {project["project_form"] for project in projects}
    used_platform_groups = {
        group
        for project in projects
        for group in project_display_groups(project)
    }
    used_sources = {project["source_status"] for project in projects}
    used_readiness = {project["readiness"] for project in projects}
    form_options = [
        (value, copy["form_labels"][value]) for value in FORM_ORDER if value in used_forms
    ]
    platform_options = [
        (group, copy["platform_group_labels"][group])
        for group in PLATFORM_GROUPS
        if group in used_platform_groups
    ]
    source_options = [
        (value, copy["source_filter_labels"][value])
        for value in SOURCE_ORDER
        if value in used_sources
    ]
    readiness_options = [
        (value, copy["readiness_labels"][value])
        for value in READINESS_ORDER
        if value in used_readiness
    ]
    return (
        '<div class="filter-panel" id="filter-panel" hidden>'
        f'<h3>{_escape(copy["filter_panel_heading"])}</h3>'
        '<form class="filter-form" id="project-filters" hidden>'
        '<div class="filter-grid">'
        + _render_select("filter-form", copy["filter_form_label"], form_options, copy)
        + _render_select("filter-platform", copy["filter_platform_label"], platform_options, copy)
        + _render_select("filter-source", copy["filter_source_label"], source_options, copy)
        + _render_select("filter-readiness", copy["filter_readiness_label"], readiness_options, copy)
        + f'<button class="button button-secondary" type="reset">{_escape(copy["filter_reset_label"])}</button>'
        + '</div></form>'
        f'<p class="filter-results" id="filter-results" role="status" aria-live="polite" hidden '
        f'data-template="{_escape(copy["filter_results_template"])}"></p>'
        '</div>'
    )


def _render_platform_groups(catalog: dict, locale: str, copy: dict) -> str:
    sections: list[str] = []
    for group in PLATFORM_GROUPS:
        projects = [
            project for project in catalog["projects"]
            if group in project_display_groups(project)
        ]
        if not projects:
            continue
        section_id = f"platform-{group}"
        cards = "\n".join(
            _render_project(project, locale, copy, group)
            for project in projects
        )
        sections.append(
            f'<section class="platform-section" id="{_escape(section_id)}" '
            f'data-platform-section="{_escape(group)}" aria-labelledby="{_escape(section_id)}-title">'
            f'<h3 id="{_escape(section_id)}-title">{_escape(copy["platform_group_labels"][group])}</h3>'
            f'<div class="product-grid">{cards}</div>'
            '</section>'
        )
    return "\n".join(sections)


def load_catalog(path: Path) -> dict:
    """Read the canonical catalog and reject invalid content before rendering."""
    catalog = json.loads(Path(path).read_text(encoding="utf-8"))
    errors = validate_catalog(catalog)
    if errors:
        raise ValueError("Catalog validation failed:\n" + "\n".join(errors))
    return catalog


def render_page(catalog: dict, locale: str) -> str:
    """Render the complete static HTML page for a supported locale."""
    if locale not in COPY:
        raise ValueError(f"Unsupported locale: {locale}")
    errors = validate_catalog(catalog)
    if errors:
        raise ValueError("Catalog validation failed:\n" + "\n".join(errors))

    copy = COPY[locale]
    canonical = f"{SITE_ROOT}/" if locale == "zh-Hans" else f"{SITE_ROOT}/en/"
    brand_url = "/" if locale == "zh-Hans" else "/en/"
    other_locale_label = "English" if locale == "zh-Hans" else "简体中文"
    language_links = (
        '<a lang="zh-Hans" href="/">简体中文</a>'
        '<a lang="en" href="/en/">English</a>'
    )
    filter_panel = _render_filter_panel(catalog, copy)
    platform_groups = _render_platform_groups(catalog, locale, copy)
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    replacements = {
        "lang": copy["lang"],
        "title": copy["title"],
        "description": copy["description"],
        "canonical": canonical,
        "brand_url": brand_url,
        "skip_link": copy["skip_link"],
        "language_nav_label": copy["language_nav_label"],
        "language_links": language_links,
        "hero_kicker": copy["hero_kicker"],
        "hero_heading": copy["hero_heading"],
        "hero_summary": copy["hero_summary"],
        "hero_illustration_alt": copy["hero_illustration_alt"],
        "browse_label": copy["browse_label"],
        "catalog_kicker": copy["catalog_kicker"],
        "catalog_heading": copy["catalog_heading"],
        "catalog_summary": copy["catalog_summary"],
        "filter_panel": filter_panel,
        "platform_groups": platform_groups,
        "other_locale_url": copy["other_locale_url"],
        "other_locale_label": other_locale_label,
        "footer_copy": copy["footer_copy"],
    }
    for key, value in replacements.items():
        escaped_value = value if key in {"language_links", "filter_panel", "platform_groups"} else _escape(value)
        template = template.replace("{{" + key + "}}", escaped_value)
    return template


def build_site(root: Path) -> None:
    """Generate both locale pages and crawl files under ``root``."""
    root = Path(root)
    catalog = load_catalog(root / "data" / "projects.json")
    (root / "en").mkdir(parents=True, exist_ok=True)
    (root / "index.html").write_text(render_page(catalog, "zh-Hans"), encoding="utf-8")
    (root / "en" / "index.html").write_text(render_page(catalog, "en"), encoding="utf-8")
    (root / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: https://hddevteam.github.io/sitemap.xml\n",
        encoding="utf-8",
    )
    urls = (f"{SITE_ROOT}/", f"{SITE_ROOT}/en/")
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{_escape(url)}</loc></url>\n" for url in urls)
        + "</urlset>\n"
    )
    (root / "sitemap.xml").write_text(sitemap, encoding="utf-8")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    try:
        build_site(root)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"Built zh-Hans and en pages for {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
