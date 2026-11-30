"""Build crawlable Simplified Chinese and English catalog pages."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

try:
    from .validate_catalog import validate_catalog
except ImportError:
    from validate_catalog import validate_catalog


SITE_ROOT = "https://hddevteam.github.io"
TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "templates" / "page.html"

COPY = {
    "zh-Hans": {
        "lang": "zh-Hans",
        "title": "HD Dev Team｜产品与开源项目",
        "description": "按用途浏览独立开发的应用、开源项目和扩展，了解支持平台、试用方式和反馈入口。",
        "skip_link": "跳到主要内容",
        "language_nav_label": "语言",
        "hero_kicker": "应用 · 开源工具 · 扩展",
        "hero_heading": "发现一个值得试用的产品",
        "hero_summary": "浏览个人开发的应用与项目，按使用场景和平台找到适合自己的工具，试用后也可以直接反馈。",
        "browse_label": "浏览全部产品与项目",
        "catalog_kicker": "产品目录",
        "catalog_heading": "应用与项目",
        "catalog_summary": "每张卡片都会说明产品类型、支持平台、源码状态，以及实际的试用和反馈入口。需要配置或自行部署的项目会明确标注。",
        "form_label": "类型",
        "platform_label": "平台",
        "source_label": "源码",
        "readiness_label": "试用状态",
        "try_label": "试用或获取",
        "feedback_label": "反馈",
        "filter_panel_heading": "按平台和项目类型筛选",
        "filter_form_label": "项目类型",
        "filter_platform_label": "平台",
        "filter_source_label": "源码状态",
        "filter_readiness_label": "试用状态",
        "filter_all_label": "全部",
        "filter_reset_label": "清除筛选",
        "filter_results_template": "显示 {visible} / {total} 个项目",
        "category_labels": {
            "writing_speaking_learning": "写作、表达与学习",
            "productivity_assistants": "效率与个人助理",
            "family_health_care": "家庭健康与照护",
            "device_photo_utilities": "设备与照片工具",
            "developer_tools": "开发者工具",
            "ai_demos_experiments": "AI 项目与实验",
        },
        "form_labels": {
            "mobile_app": "移动应用",
            "desktop_app": "桌面应用",
            "vscode_extension": "VS Code 扩展",
            "browser_extension": "浏览器扩展",
            "web_app_demo": "Web 应用或演示",
            "library_or_tool": "库或工具",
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
            "ready": "可直接试用",
            "setup_required": "需要配置",
            "experimental": "实验项目",
        },
        "source_status_labels": {
            "not_public": "源码未公开",
            "not_applicable": "不适用",
            "public_source_unlicensed": "源码可查看，许可证未确认",
        },
        "source_filter_labels": {
            "open_source": "开源",
            "public_source_unlicensed": "源码可查看，许可证未确认",
            "not_public": "源码未公开",
            "not_applicable": "不适用",
        },
        "open_source_prefix": "开源",
        "other_locale_url": "/en/",
        "other_locale_label": "English",
        "footer_copy": "HD Dev Team 的应用与项目目录。产品可用平台和要求以各自商店或项目页面为准。",
    },
    "en": {
        "lang": "en",
        "title": "HD Dev Team | Apps and Open-Source Projects",
        "description": "Browse independently built apps, open-source projects, and extensions by task and platform, with direct try and feedback links.",
        "skip_link": "Skip to main content",
        "language_nav_label": "Language",
        "hero_kicker": "Apps · Open-source tools · Extensions",
        "hero_heading": "Find a product you would like to try",
        "hero_summary": "Explore independently built apps and projects, find a useful tool by task and platform, then share feedback after trying it.",
        "browse_label": "Browse all products and projects",
        "catalog_kicker": "Product directory",
        "catalog_heading": "Apps and projects",
        "catalog_summary": "Each card shows the project type, supported platforms, source status, and real try and feedback destinations. Projects that need setup or self-hosting are labeled.",
        "form_label": "Type",
        "platform_label": "Platform",
        "source_label": "Source",
        "readiness_label": "Try status",
        "try_label": "Try or get it",
        "feedback_label": "Feedback",
        "filter_panel_heading": "Filter by type and platform",
        "filter_form_label": "Project type",
        "filter_platform_label": "Platform",
        "filter_source_label": "Source status",
        "filter_readiness_label": "Try status",
        "filter_all_label": "All",
        "filter_reset_label": "Clear filters",
        "filter_results_template": "Showing {visible} of {total} projects",
        "category_labels": {
            "writing_speaking_learning": "Writing, speaking & learning",
            "productivity_assistants": "Productivity & personal assistants",
            "family_health_care": "Family health & care",
            "device_photo_utilities": "Device & photo utilities",
            "developer_tools": "Developer tools",
            "ai_demos_experiments": "AI projects & experiments",
        },
        "form_labels": {
            "mobile_app": "Mobile app",
            "desktop_app": "Desktop app",
            "vscode_extension": "VS Code extension",
            "browser_extension": "Browser extension",
            "web_app_demo": "Web app or demo",
            "library_or_tool": "Library or tool",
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
            "ready": "Ready to try",
            "setup_required": "Requires setup",
            "experimental": "Experimental",
        },
        "source_status_labels": {
            "not_public": "Source not public",
            "not_applicable": "Not applicable",
            "public_source_unlicensed": "Public source, license unverified",
        },
        "source_filter_labels": {
            "open_source": "Open source",
            "public_source_unlicensed": "Public source, license unverified",
            "not_public": "Source not public",
            "not_applicable": "Not applicable",
        },
        "open_source_prefix": "Open source",
        "other_locale_url": "/",
        "other_locale_label": "简体中文",
        "footer_copy": "HD Dev Team's directory of apps and projects. Check each store or project page for current availability and requirements.",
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
    return (
        f'<a class="{class_name}" href="{_escape(url)}" '
        f'data-kind="{_escape(action["kind"])}"{primary_attr}{platforms_attr} '
        'target="_blank" rel="noopener noreferrer">'
        f'{_localized(action["label"], locale)}<span aria-hidden="true">↗</span></a>'
    )


def _source_label(project: dict, copy: dict) -> str:
    source_status = project["source_status"]
    if source_status == "open_source":
        return f'{copy["open_source_prefix"]} · {_escape(project["license"])}'
    return _escape(copy["source_status_labels"][source_status])


def _render_project(project: dict, locale: str, copy: dict) -> str:
    form = _escape(copy["form_labels"][project["project_form"]])
    platforms = "".join(
        f'<span class="chip">{_escape(copy["platform_labels"][platform])}</span>'
        for platform in project["platforms"]
    )
    metadata = (
        f'<li><span class="metadata-label">{_escape(copy["form_label"])}</span><span>{form}</span></li>'
        f'<li><span class="metadata-label">{_escape(copy["platform_label"])}</span><span class="chip-list">{platforms}</span></li>'
        f'<li><span class="metadata-label">{_escape(copy["source_label"])}</span>'
        f'<span class="source-status source-status--{_escape(project["source_status"])}">{_source_label(project, copy)}</span></li>'
        f'<li><span class="metadata-label">{_escape(copy["readiness_label"])}</span>'
        f'<span class="readiness readiness--{_escape(project["readiness"])}">{_escape(copy["readiness_labels"][project["readiness"]])}</span></li>'
    )
    actions = "".join(_render_action(action, locale) for action in project["actions"])
    feedback = "".join(_render_action(action, locale, feedback=True) for action in project["feedback_actions"])
    return (
        f'<article class="product-card" id="project-{_escape(project["id"])}" '
        f'data-project-id="{_escape(project["id"])}" '
        f'data-category="{_escape(project["primary_category"])}" '
        f'data-project-form="{_escape(project["project_form"])}" '
        f'data-platforms="{_escape(",".join(project["platforms"]))}" '
        f'data-source-status="{_escape(project["source_status"])}" '
        f'data-readiness="{_escape(project["readiness"])}">'
        '<header class="product-card__header">'
        f'<h4>{_localized(project["name"], locale)}</h4>'
        '</header>'
        f'<p class="product-card__summary">{_localized(project["summary"], locale)}</p>'
        f'<ul class="metadata-list">{metadata}</ul>'
        '<div class="product-card__actions">'
        f'<h4>{_escape(copy["try_label"])}</h4><div class="action-list">{actions}</div>'
        '</div>'
        '<div class="feedback-actions">'
        f'<span class="feedback-actions__label">{_escape(copy["feedback_label"])}</span>{feedback}'
        '</div>'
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
PLATFORM_ORDER = ["ios", "ipados", "watchos", "android", "macos", "windows", "linux", "vscode", "browser", "web"]
SOURCE_ORDER = ["open_source", "public_source_unlicensed", "not_public", "not_applicable"]
READINESS_ORDER = ["ready", "setup_required", "experimental"]
CATEGORY_ORDER = [
    "writing_speaking_learning",
    "productivity_assistants",
    "family_health_care",
    "device_photo_utilities",
    "developer_tools",
    "ai_demos_experiments",
]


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
    used_platforms = {platform for project in projects for platform in project["platforms"]}
    form_options = [
        (value, copy["form_labels"][value]) for value in FORM_ORDER if value in used_forms
    ]
    platform_options = [
        (value, copy["platform_labels"][value]) for value in PLATFORM_ORDER if value in used_platforms
    ]
    source_options = [(value, copy["source_filter_labels"][value]) for value in SOURCE_ORDER]
    readiness_options = [(value, copy["readiness_labels"][value]) for value in READINESS_ORDER]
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


def _render_category_groups(catalog: dict, locale: str, copy: dict) -> str:
    projects_by_category: dict[str, list[dict]] = {category: [] for category in CATEGORY_ORDER}
    for project in catalog["projects"]:
        projects_by_category[project["primary_category"]].append(project)
    sections: list[str] = []
    for category in CATEGORY_ORDER:
        projects = projects_by_category[category]
        if not projects:
            continue
        category_id = f"category-{category}"
        cards = "\n".join(_render_project(project, locale, copy) for project in projects)
        sections.append(
            f'<section class="category-section" id="{_escape(category_id)}" '
            f'data-category-section="{_escape(category)}" aria-labelledby="{_escape(category_id)}-title">'
            f'<h3 id="{_escape(category_id)}-title">{_escape(copy["category_labels"][category])}</h3>'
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
    category_groups = _render_category_groups(catalog, locale, copy)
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
        "browse_label": copy["browse_label"],
        "catalog_kicker": copy["catalog_kicker"],
        "catalog_heading": copy["catalog_heading"],
        "catalog_summary": copy["catalog_summary"],
        "filter_panel": filter_panel,
        "category_groups": category_groups,
        "other_locale_url": copy["other_locale_url"],
        "other_locale_label": other_locale_label,
        "footer_copy": copy["footer_copy"],
    }
    for key, value in replacements.items():
        escaped_value = value if key in {"language_links", "filter_panel", "category_groups"} else _escape(value)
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
