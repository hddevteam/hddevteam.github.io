"""Build crawlable Simplified Chinese and English catalog pages."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

try:
    from .validate_catalog import PLATFORM_GROUPS, PLATFORM_TO_GROUP, project_display_groups, validate_catalog
except ImportError:
    from validate_catalog import PLATFORM_GROUPS, PLATFORM_TO_GROUP, project_display_groups, validate_catalog


SITE_ROOT = "https://hddevteam.github.io"
TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "templates" / "page.html"

COPY = {
    "zh-Hans": {
        "lang": "zh-Hans",
        "og_locale": "zh_CN",
        "title": "HDDevTeam｜让创作、日常记录与效率更顺手的应用与工具",
        "description": "探索我们为 iPhone、Android、Mac、Apple Watch、VS Code 与浏览器打造的实用 App 与效率工具——专注解决创作录制、家庭记录与日常办公中的真实痛点。",
        "skip_link": "跳到主要内容",
        "language_nav_label": "语言",
        "hero_kicker": "iPhone · iPad · Apple Watch · Mac · Android · VS Code",
        "hero_heading": "把繁琐交给工具，把精力留给生活与创作",
        "hero_summary": "从不卡壳的语音跟随提词录制、抬腕即记的手表录音，到陪伴全家的成长健康记录与编辑器效率插件——这里每一款产品，都源于我们想把日常小事做得更省心的初衷。挑一款适合你设备的试试看。",
        "hero_illustration_alt": "在办公、旅途与居家日常中，用手机、电脑和手表轻松完成创作与记录。",
        "browse_label": "查看精选主打",
        "quick_jump_label": "直达你的平台",
        "featured_kicker": "人气首选",
        "featured_heading": "最多人正在用的精选主打",
        "featured_summary": "不知道从哪款开始？这几款是我们最受好评的日常主力应用——装上就能立刻省下时间。",
        "featured_badge": "精选推荐",
        "catalog_kicker": "按设备与场景探索",
        "catalog_heading": "按你常用的设备浏览全部产品",
        "catalog_summary": "无论你常用 iPhone、Mac、Android 还是 VS Code，都可以直接在对应分类下找到趁手的工具，一键前往应用商店下载或在线体验。",
        "archived_summary_label": "早期经典开源项目归档（{count} 款）",
        "archived_description": "我们早年开源的桌面端工程存档，保留完整源码供开发者学习与自由二次定制。",
        "related_prefix": "同场景搭配",
        "form_label": "形态",
        "platform_label": "支持设备",
        "source_label": "开源",
        "readiness_label": "上手方式",
        "try_label": "立即下载或体验",
        "feedback_label": "需要帮助？",
        "review_label": "用户评价",
        "review_source_label": "在商店查看评价",
        "filter_toggle_label": "筛选产品",
        "filter_panel_heading": "快速找到你需要的工具",
        "filter_form_label": "产品形态",
        "filter_platform_label": "使用平台",
        "filter_source_label": "开源情况",
        "filter_readiness_label": "上手方式",
        "filter_all_label": "全部",
        "filter_reset_label": "重置筛选",
        "filter_results_template": "为你找到 {visible} 款产品（共 {total} 款）",
        "platform_quick_labels": {
            "apple_mobile_watch": "iPhone / Watch",
            "macos": "Mac",
            "android": "Android",
            "vscode": "VS Code",
            "browser": "Chrome / Edge",
            "web": "Web",
            "windows": "Windows",
            "linux": "Linux",
        },
        "platform_group_labels": {
            "apple_mobile_watch": "iPhone、iPad 与 Apple Watch",
            "android": "Android 手机与平板",
            "macos": "Mac 桌面应用",
            "windows": "Windows 应用",
            "linux": "Linux",
            "vscode": "VS Code 效率扩展",
            "browser": "Chrome / Edge 浏览器扩展",
            "web": "Web 在线体验与自托管方案",
            "archived": "早期经典开源归档",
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
        "direct_email_label": "邮件联系我们",
        "direct_email_url": "mailto:ming2025tech@gmail.com?subject=%5BHDDevTeam%5D%20%E4%BA%A7%E5%93%81%E5%92%A8%E8%AF%A2%E4%B8%8E%E5%90%88%E4%BD%9C",
        "other_locale_url": "/en/",
        "other_locale_label": "English",
        "footer_copy": "感谢体验我们（HDDevTeam）用心打磨的每一款工具。每张卡片均提供自动归类的邮件直达入口，欢迎随时来信交流。",
    },
    "en": {
        "lang": "en",
        "og_locale": "en_US",
        "title": "HDDevTeam | Thoughtful Apps & Tools for Everyday Work, Life & Creativity",
        "description": "Discover focused apps and productivity tools we build for iPhone, Android, Mac, Apple Watch, VS Code, and the web—designed to save you time in recording, family tracking, and daily workflows.",
        "skip_link": "Skip to main content",
        "language_nav_label": "Language",
        "hero_kicker": "iPhone · iPad · Apple Watch · Mac · Android · VS Code",
        "hero_heading": "Less friction in your day, more flow in what matters",
        "hero_summary": "From voice-following teleprompting and eyes-free Apple Watch recording to family trackers and one-click VS Code helpers—every app here is something we built to solve a real everyday headache. Pick your device and find your next favorite tool.",
        "hero_illustration_alt": "Using thoughtful apps on phones, a laptop, and a smartwatch at work, on the go, and at home.",
        "browse_label": "See featured picks",
        "quick_jump_label": "Jump to your device",
        "featured_kicker": "Most loved",
        "featured_heading": "Start with our flagship favorites",
        "featured_summary": "Not sure where to begin? These are the everyday apps creators and families reach for most—install in seconds and feel the difference right away.",
        "featured_badge": "Featured",
        "catalog_kicker": "Explore by device",
        "catalog_heading": "Browse all apps & tools for your setup",
        "catalog_summary": "Whether you live on iPhone, Mac, Android, or inside VS Code, jump straight to your platform below to see what each app can do for you and grab it in seconds.",
        "archived_summary_label": "Classic open-source archive ({count})",
        "archived_description": "Earlier open-source desktop codebases we keep online for reference, learning, and custom forks.",
        "related_prefix": "Pairs great with",
        "form_label": "Format",
        "platform_label": "Works on",
        "source_label": "Open source",
        "readiness_label": "Getting started",
        "try_label": "Get started",
        "feedback_label": "Need a hand?",
        "review_label": "User review",
        "review_source_label": "Read on the store",
        "filter_toggle_label": "Filter apps",
        "filter_panel_heading": "Quickly narrow down what you need",
        "filter_form_label": "Format",
        "filter_platform_label": "Your platform",
        "filter_source_label": "Open source",
        "filter_readiness_label": "Getting started",
        "filter_all_label": "All",
        "filter_reset_label": "Reset",
        "filter_results_template": "Showing {visible} of {total} apps & tools",
        "platform_quick_labels": {
            "apple_mobile_watch": "iPhone / Watch",
            "macos": "Mac",
            "android": "Android",
            "vscode": "VS Code",
            "browser": "Chrome / Edge",
            "web": "Web",
            "windows": "Windows",
            "linux": "Linux",
        },
        "platform_group_labels": {
            "apple_mobile_watch": "iPhone, iPad & Apple Watch",
            "android": "Android Phones & Tablets",
            "macos": "Mac Apps",
            "windows": "Windows Apps",
            "linux": "Linux",
            "vscode": "VS Code Productivity Extensions",
            "browser": "Chrome & Edge Extensions",
            "web": "Web Demos & Self-Hosted Apps",
            "archived": "Classic Open-Source Archive",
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
        "direct_email_label": "Email us directly",
        "direct_email_url": "mailto:ming2025tech@gmail.com?subject=%5BHDDevTeam%5D%20Product%20Inquiry",
        "other_locale_url": "/",
        "other_locale_label": "简体中文",
        "footer_copy": "Crafted with care by us at HDDevTeam. Every card includes a pre-tagged email link so your questions and ideas land right in the right inbox.",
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


def _render_review(project: dict, locale: str, copy: dict, platform_group: str | None) -> str:
    reviews = project.get("reviews", [])
    if platform_group is None:
        matching_reviews = reviews
    else:
        matching_reviews = [
            review for review in reviews
            if platform_group == "archived" or any(
                PLATFORM_TO_GROUP.get(platform) == platform_group
                for platform in review["platforms"]
            )
        ]
    if not matching_reviews:
        return ""
    review = matching_reviews[0]
    meta_parts: list[str] = []
    if review.get("author"):
        meta_parts.append(f'<span class="product-review__author">{_escape(review["author"])}</span>')
    meta_parts.append(_escape(review["source_label"]))
    if review.get("rating") is not None:
        meta_parts.append(_escape(f'{review["rating"]}★'))
    meta_parts.append(_escape(review["published_at"]))
    context_note = ""
    if review.get("context_note"):
        context_note = (
            f'<p class="product-review__context">'
            f'{_localized(review["context_note"], locale)}</p>'
        )
    return (
        f'<figure class="product-review" aria-label="{_escape(copy["review_label"])}">'
        f'<blockquote><p>“{_escape(review["quote"])}”</p></blockquote>'
        f'<figcaption class="product-review__label">{" · ".join(meta_parts)}</figcaption>'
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


def _primary_anchor_for_project(project: dict) -> str:
    groups = project_display_groups(project)
    for ordered_group in tuple(PLATFORM_GROUPS) + ("archived",):
        if ordered_group in groups:
            return f'#project-{project["id"]}-{ordered_group}'
    return "#products"


def _render_related_product(project: dict, projects_by_id: dict[str, dict], locale: str, copy: dict) -> str:
    related = project.get("related_product")
    if not related:
        return ""
    target = projects_by_id.get(related["id"])
    if not target:
        return ""
    target_anchor = _primary_anchor_for_project(target)
    return (
        '<p class="product-card__related">'
        f'<span class="product-card__related-tag">{_escape(copy["related_prefix"])}</span>'
        f'<a href="{_escape(target_anchor)}">{_localized(related["note"], locale)} →</a>'
        '</p>'
    )


def _render_badge_strip(project: dict, locale: str, copy: dict, *, featured_card: bool = False) -> str:
    badges: list[str] = []
    if featured_card:
        badges.append(f'<span class="chip chip--featured">{_escape(copy["featured_badge"])}</span>')
    for highlight in project.get("highlights", []):
        badges.append(f'<span class="chip chip--highlight">{_localized(highlight, locale)}</span>')
    for platform in project["platforms"]:
        badges.append(f'<span class="chip">{_escape(copy["platform_labels"][platform])}</span>')
    if project["source_status"] != "not_public":
        badges.append(
            f'<span class="source-status source-status--{_escape(project["source_status"])}">'
            f'{_source_label(project, copy)}</span>'
        )
    if project["readiness"] != "ready":
        badges.append(
            f'<span class="readiness readiness--{_escape(project["readiness"])}">'
            f'{_escape(copy["readiness_labels"][project["readiness"]])}</span>'
        )
    return f'<div class="card-badges" aria-label="{_escape(copy["platform_label"])}">{"".join(badges)}</div>'


def _render_project(
    project: dict,
    locale: str,
    copy: dict,
    platform_group: str,
    projects_by_id: dict[str, dict],
) -> str:
    badges = _render_badge_strip(project, locale, copy)
    available_actions = _select_group_actions(project["actions"], platform_group)
    actions = "".join(_render_action(action, locale) for action in available_actions)
    feedback = "".join(_render_action(action, locale, feedback=True) for action in project["feedback_actions"])
    review = _render_review(project, locale, copy, platform_group)
    related_callout = _render_related_product(project, projects_by_id, locale, copy)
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
        '<div class="product-card__title-group">'
        f'<h4>{_localized(project["name"], locale)}</h4>'
        f'<span class="product-card__form">{_escape(copy["form_labels"][project["project_form"]])}</span>'
        '</div>'
        '</header>'
        f'{badges}'
        f'<p class="product-card__summary">{_localized(project["summary"], locale)}</p>'
        f'{review}'
        f'{related_callout}'
        '<div class="product-card__actions">'
        f'<h4>{_escape(copy["try_label"])}</h4><div class="action-list">{actions}</div>'
        '</div>'
        f'{feedback_section}'
        '</article>'
    )


def _render_featured_card(project: dict, locale: str, copy: dict) -> str:
    badges = _render_badge_strip(project, locale, copy, featured_card=True)
    actions = "".join(_render_action(action, locale) for action in project["actions"])
    review = _render_review(project, locale, copy, None)
    return (
        f'<article class="product-card product-card--featured" id="featured-{_escape(project["id"])}">'
        '<header class="product-card__header">'
        f'<img class="product-card__icon" src="{_escape(project["icon"])}" alt="" aria-hidden="true" width="56" height="56" loading="lazy" decoding="async">'
        '<div class="product-card__title-group">'
        f'<h3>{_localized(project["name"], locale)}</h3>'
        f'<span class="product-card__form">{_escape(copy["form_labels"][project["project_form"]])}</span>'
        '</div>'
        '</header>'
        f'{badges}'
        f'<p class="product-card__summary">{_localized(project["summary"], locale)}</p>'
        f'{review}'
        '<div class="product-card__actions">'
        f'<div class="action-list">{actions}</div>'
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


QUICK_JUMP_ORDER = ("apple_mobile_watch", "macos", "android", "vscode", "browser", "web", "windows", "linux")


def _render_platform_quick_nav(catalog: dict, copy: dict) -> str:
    used_groups = {
        group
        for project in catalog["projects"]
        for group in project_display_groups(project)
        if group in PLATFORM_GROUPS
    }
    pills = "".join(
        f'<a class="platform-pill" href="#platform-{_escape(group)}">'
        f'{_escape(copy["platform_quick_labels"][group])}</a>'
        for group in QUICK_JUMP_ORDER
        if group in used_groups
    )
    return (
        f'<nav class="platform-quick-nav" aria-label="{_escape(copy["quick_jump_label"])}">'
        f'<span class="platform-quick-nav__label">{_escape(copy["quick_jump_label"])}:</span>'
        f'{pills}</nav>'
    )


def _render_featured_section(catalog: dict, locale: str, copy: dict) -> str:
    featured_projects = [
        project for project in catalog["projects"]
        if project.get("featured") is True and not project.get("archived")
    ]
    if not featured_projects:
        return ""
    cards = "\n".join(
        _render_featured_card(project, locale, copy)
        for project in featured_projects
    )
    return (
        '<section class="featured-showcase" id="featured" aria-labelledby="featured-title">'
        '<div class="section-heading">'
        '<div>'
        f'<p class="eyebrow">{_escape(copy["featured_kicker"])}</p>'
        f'<h2 id="featured-title">{_escape(copy["featured_heading"])}</h2>'
        '</div>'
        f'<p>{_escape(copy["featured_summary"])}</p>'
        '</div>'
        f'<div class="product-grid product-grid--featured">{cards}</div>'
        '</section>'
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
        for group in tuple(PLATFORM_GROUPS) + ("archived",)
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
        '<div class="filter-panel__bar">'
        f'<button class="button button-secondary filter-toggle" id="filter-toggle" type="button" aria-expanded="false" aria-controls="project-filters">{_escape(copy["filter_toggle_label"])}</button>'
        f'<p class="filter-results" id="filter-results" role="status" aria-live="polite" hidden data-template="{_escape(copy["filter_results_template"])}"></p>'
        '</div>'
        '<form class="filter-form" id="project-filters" hidden>'
        f'<h3>{_escape(copy["filter_panel_heading"])}</h3>'
        '<div class="filter-grid">'
        + _render_select("filter-form", copy["filter_form_label"], form_options, copy)
        + _render_select("filter-platform", copy["filter_platform_label"], platform_options, copy)
        + _render_select("filter-source", copy["filter_source_label"], source_options, copy)
        + _render_select("filter-readiness", copy["filter_readiness_label"], readiness_options, copy)
        + f'<button class="button button-secondary" type="reset">{_escape(copy["filter_reset_label"])}</button>'
        + '</div></form>'
        '</div>'
    )


def _render_platform_groups(catalog: dict, locale: str, copy: dict) -> str:
    projects_by_id = {project["id"]: project for project in catalog["projects"]}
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
            _render_project(project, locale, copy, group, projects_by_id)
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


def _render_archived_section(catalog: dict, locale: str, copy: dict) -> str:
    projects_by_id = {project["id"]: project for project in catalog["projects"]}
    archived_projects = [
        project for project in catalog["projects"]
        if "archived" in project_display_groups(project)
    ]
    if not archived_projects:
        return ""
    cards = "\n".join(
        _render_project(project, locale, copy, "archived", projects_by_id)
        for project in archived_projects
    )
    summary_text = copy["archived_summary_label"].replace("{count}", str(len(archived_projects)))
    return (
        '<section class="platform-section archived-section" id="platform-archived" '
        'data-platform-section="archived" aria-labelledby="platform-archived-title">'
        '<details class="archived-details" id="archived-details">'
        f'<summary id="platform-archived-title">{_escape(summary_text)}</summary>'
        f'<p class="archived-section__note">{_escape(copy["archived_description"])}</p>'
        f'<div class="product-grid">{cards}</div>'
        '</details>'
        '</section>'
    )


def _render_json_ld(catalog: dict, locale: str, copy: dict, canonical: str) -> str:
    lang_key = "zh" if locale == "zh-Hans" else "en"
    items = []
    for index, project in enumerate(catalog["projects"], start=1):
        primary_action = next(
            (action for action in project["actions"] if action.get("primary") is True),
            project["actions"][0],
        )
        url = (
            primary_action["url_by_locale"][lang_key]
            if primary_action.get("url_by_locale")
            else primary_action["url"]
        )
        app_item: dict[str, object] = {
            "@type": "SoftwareApplication",
            "name": project["name"][lang_key],
            "description": project["summary"][lang_key],
            "url": url,
            "image": f"{SITE_ROOT}{project['icon']}",
            "operatingSystem": ", ".join(
                copy["platform_labels"][platform] for platform in project["platforms"]
            ),
            "applicationCategory": copy["form_labels"][project["project_form"]],
            "author": {
                "@type": "Organization",
                "name": "HDDevTeam",
                "url": f"{SITE_ROOT}/",
            },
        }
        items.append({
            "@type": "ListItem",
            "position": index,
            "item": app_item,
        })
    payload = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": copy["title"],
        "description": copy["description"],
        "url": canonical,
        "inLanguage": locale,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(items),
            "itemListElement": items,
        },
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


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
    platform_quick_nav = _render_platform_quick_nav(catalog, copy)
    featured_section = _render_featured_section(catalog, locale, copy)
    filter_panel = _render_filter_panel(catalog, copy)
    platform_groups = _render_platform_groups(catalog, locale, copy)
    archived_section = _render_archived_section(catalog, locale, copy)
    json_ld = _render_json_ld(catalog, locale, copy, canonical)
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    raw_html_keys = {
        "language_links",
        "platform_quick_nav",
        "featured_section",
        "filter_panel",
        "platform_groups",
        "archived_section",
        "json_ld",
    }
    replacements = {
        "lang": copy["lang"],
        "og_locale": copy["og_locale"],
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
        "platform_quick_nav": platform_quick_nav,
        "featured_section": featured_section,
        "catalog_kicker": copy["catalog_kicker"],
        "catalog_heading": copy["catalog_heading"],
        "catalog_summary": copy["catalog_summary"],
        "filter_panel": filter_panel,
        "platform_groups": platform_groups,
        "archived_section": archived_section,
        "json_ld": json_ld,
        "direct_email_label": copy["direct_email_label"],
        "direct_email_url": copy["direct_email_url"],
        "other_locale_url": copy["other_locale_url"],
        "other_locale_label": other_locale_label,
        "footer_copy": copy["footer_copy"],
    }
    for key, value in replacements.items():
        escaped_value = value if key in raw_html_keys else _escape(value)
        template = template.replace("{{" + key + "}}", escaped_value)
    return template


def _preferred_seo_action(project: dict) -> dict:
    """Prefer owned product websites/demos over app-store URLs so SEO link equity stays in the portfolio."""
    for preferred_kind in ("website", "demo"):
        for action in project["actions"]:
            if action.get("kind") == preferred_kind:
                return action
    return next(
        (action for action in project["actions"] if action.get("primary") is True),
        project["actions"][0],
    )


def render_cross_promo_script(catalog: dict) -> str:
    """Build an SEO-friendly Light DOM progressive-enhancement widget for *.github.io product sites."""
    items = []
    for project in catalog["projects"]:
        if project.get("archived") is True:
            continue
        seo_action = _preferred_seo_action(project)
        store_action = next(
            (action for action in project["actions"] if action.get("primary") is True),
            project["actions"][0],
        )
        seo_urls = seo_action.get("url_by_locale")
        store_urls = store_action.get("url_by_locale")
        items.append({
            "id": project["id"],
            "featured": bool(project.get("featured")),
            "icon": f"{SITE_ROOT}{project['icon']}",
            "name": project["name"],
            "summary": project["summary"],
            "cta": seo_action["label"],
            "url": seo_urls if seo_urls else {"zh": seo_action["url"], "en": seo_action["url"]},
            "store_cta": store_action["label"] if store_action is not seo_action else None,
            "store_url": (
                (store_urls if store_urls else {"zh": store_action["url"], "en": store_action["url"]})
                if store_action is not seo_action
                else None
            ),
        })
    payload = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    return f"""/* Generated by scripts/build_site.py — do not edit directly. */
(() => {{
  const PRODUCTS = {payload};
  const HUB = "{SITE_ROOT}";
  const STYLE_ID = "hddevteam-cross-promo-styles";
  const scriptEl = document.currentScript;

  const ensureStyles = () => {{
    if (document.getElementById(STYLE_ID)) return;
    const style = document.createElement("style");
    style.id = STYLE_ID;
    style.textContent = `
      .hd-promo {{ display: block; margin: 2.5rem auto; max-width: 1120px; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #172b3a; line-height: 1.5; }}
      .hd-promo__box {{ padding: 1.2rem 1.3rem; border: 1px solid #d5e2e0; border-radius: 16px; background: linear-gradient(180deg, #f2f9f7 0%, #ffffff 100%); box-sizing: border-box; }}
      .hd-promo__top {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 0.75rem; margin-bottom: 0.9rem; }}
      .hd-promo__title {{ margin: 0; font-size: 1rem; font-weight: 750; color: #172b3a; }}
      .hd-promo__more {{ font-size: 0.86rem; font-weight: 700; color: #075c56; text-decoration: none; }}
      .hd-promo__more:hover {{ text-decoration: underline; }}
      .hd-promo__grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0.85rem; }}
      .hd-promo__card {{ display: flex; flex-direction: column; gap: 0.55rem; padding: 0.9rem; border: 1px solid #dce6e9; border-radius: 12px; background: #fff; color: inherit; box-sizing: border-box; transition: border-color 0.15s ease, box-shadow 0.15s ease; }}
      .hd-promo__card:hover {{ border-color: #087c72; box-shadow: 0 6px 18px rgba(8, 124, 114, 0.09); }}
      .hd-promo__head {{ display: flex; align-items: center; gap: 0.65rem; text-decoration: none; color: inherit; }}
      .hd-promo__icon {{ width: 40px; height: 40px; border-radius: 10px; object-fit: cover; flex: 0 0 40px; border: 1px solid rgba(23, 43, 58, 0.08); }}
      .hd-promo__name {{ margin: 0; font-size: 0.95rem; font-weight: 700; color: #172b3a; }}
      .hd-promo__desc {{ margin: 0; font-size: 0.82rem; line-height: 1.48; color: #536779; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
      .hd-promo__links {{ margin-top: auto; display: flex; flex-wrap: wrap; gap: 0.65rem; align-items: center; padding-top: 0.2rem; }}
      .hd-promo__cta {{ font-size: 0.8rem; font-weight: 700; color: #087c72; text-decoration: none; }}
      .hd-promo__cta:hover {{ text-decoration: underline; }}
      .hd-promo__store {{ font-size: 0.78rem; color: #536779; text-decoration: none; }}
      .hd-promo__store:hover {{ color: #075c56; text-decoration: underline; }}
      @media (prefers-reduced-motion: reduce) {{
        .hd-promo__card {{ transition: none; }}
      }}
    `;
    document.head.appendChild(style);
  }};

  const resolveContainer = () => {{
    const explicit = document.getElementById("hddevteam-cross-promo");
    if (explicit) return explicit;
    if (scriptEl && scriptEl.parentElement) {{
      const wrapper = document.createElement("nav");
      wrapper.id = "hddevteam-cross-promo";
      scriptEl.parentElement.insertBefore(wrapper, scriptEl);
      return wrapper;
    }}
    return null;
  }};

  const mount = () => {{
    const host = resolveContainer();
    if (!host || host.dataset.mounted === "true") return;
    host.dataset.mounted = "true";
    ensureStyles();
    host.classList.add("hd-promo");

    const rawLang = (host.dataset.lang || document.documentElement.lang || "en").toLowerCase();
    const isZh = rawLang.startsWith("zh");
    const langKey = isZh ? "zh" : "en";
    const currentId = (host.dataset.current || "").trim();
    const pickIds = (host.dataset.picks || "")
      .split(",")
      .map((id) => id.trim())
      .filter(Boolean);
    const limit = Math.max(1, Math.min(4, Number.parseInt(host.dataset.limit || "3", 10) || 3));

    const byId = new Map(PRODUCTS.map((item) => [item.id, item]));
    const picked = pickIds
      .filter((id) => id !== currentId && byId.has(id))
      .map((id) => byId.get(id));
    const pickedSet = new Set(picked.map((item) => item.id));
    const remaining = PRODUCTS.filter((item) => item.id !== currentId && !pickedSet.has(item.id));
    const ordered = [
      ...picked,
      ...remaining.filter((item) => item.featured),
      ...remaining.filter((item) => !item.featured),
    ].slice(0, limit);

    const hubHref = `${{HUB}}${{isZh ? "/" : "/en/"}}`;
    const heading = isZh ? "由 HDDevTeam 打造 · 猜你也会用得上" : "More tools from HDDevTeam";
    const allLabel = isZh ? "浏览我们的全部工具 →" : "See all our apps & tools →";
    host.setAttribute("aria-label", heading);

    const box = document.createElement("div");
    box.className = "hd-promo__box";

    const top = document.createElement("div");
    top.className = "hd-promo__top";
    const h = document.createElement("p");
    h.className = "hd-promo__title";
    h.textContent = heading;
    const more = document.createElement("a");
    more.className = "hd-promo__more";
    more.href = hubHref;
    more.textContent = allLabel;
    top.append(h, more);

    const grid = document.createElement("div");
    grid.className = "hd-promo__grid";
    ordered.forEach((item) => {{
      const card = document.createElement("article");
      card.className = "hd-promo__card";

      const head = document.createElement("a");
      head.className = "hd-promo__head";
      head.href = item.url[langKey];
      const img = document.createElement("img");
      img.className = "hd-promo__icon";
      img.src = item.icon;
      img.alt = "";
      img.loading = "lazy";
      const name = document.createElement("p");
      name.className = "hd-promo__name";
      name.textContent = item.name[langKey];
      head.append(img, name);

      const desc = document.createElement("p");
      desc.className = "hd-promo__desc";
      desc.textContent = item.summary[langKey];

      const links = document.createElement("div");
      links.className = "hd-promo__links";
      const cta = document.createElement("a");
      cta.className = "hd-promo__cta";
      cta.href = item.url[langKey];
      cta.textContent = `${{item.cta[langKey]}} →`;
      links.appendChild(cta);

      if (item.store_url && item.store_cta) {{
        const store = document.createElement("a");
        store.className = "hd-promo__store";
        store.href = item.store_url[langKey];
        store.target = "_blank";
        store.rel = "noopener noreferrer";
        store.textContent = `${{item.store_cta[langKey]}} ↗`;
        links.appendChild(store);
      }}

      card.append(head, desc, links);
      grid.appendChild(card);
    }});

    box.append(top, grid);
    host.replaceChildren(box);
  }};

  if (document.readyState === "loading") {{
    document.addEventListener("DOMContentLoaded", mount, {{ once: true }});
  }} else {{
    mount();
  }}
}})();
"""


def build_site(root: Path) -> None:
    """Generate both locale pages, embed widget, and crawl files under ``root``."""
    root = Path(root)
    catalog = load_catalog(root / "data" / "projects.json")
    (root / "en").mkdir(parents=True, exist_ok=True)
    (root / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (root / "index.html").write_text(render_page(catalog, "zh-Hans"), encoding="utf-8")
    (root / "en" / "index.html").write_text(render_page(catalog, "en"), encoding="utf-8")
    (root / "assets" / "js" / "cross-promo.js").write_text(
        render_cross_promo_script(catalog),
        encoding="utf-8",
    )
    (root / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: https://hddevteam.github.io/sitemap.xml\n",
        encoding="utf-8",
    )
    urls = sitemap_urls(catalog)
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{_escape(url)}</loc></url>\n" for url in urls)
        + "</urlset>\n"
    )
    (root / "sitemap.xml").write_text(sitemap, encoding="utf-8")


def sitemap_urls(catalog: dict) -> tuple[str, ...]:
    """Return canonical portfolio routes and project pages hosted on this site."""
    urls = [f"{SITE_ROOT}/", f"{SITE_ROOT}/en/"]
    for project in catalog["projects"]:
        for action in project.get("actions", []):
            if action.get("kind") not in {"website", "demo"}:
                continue
            parts = urlsplit(action.get("url", ""))
            if parts.scheme != "https" or parts.netloc.lower() != "hddevteam.github.io":
                continue
            url = urlunsplit((parts.scheme, parts.netloc.lower(), parts.path, "", ""))
            if url and url not in urls:
                urls.append(url)
    return tuple(urls)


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
