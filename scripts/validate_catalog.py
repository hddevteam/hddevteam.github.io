"""Validate the canonical product catalog without making network requests."""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


PROJECT_FORMS = {
    "mobile_app",
    "desktop_app",
    "vscode_extension",
    "browser_extension",
    "web_app_demo",
    "library_or_tool",
}
PLATFORMS = {
    "ios",
    "ipados",
    "watchos",
    "android",
    "macos",
    "windows",
    "linux",
    "vscode",
    "browser",
    "web",
}
PLATFORM_GROUPS = {
    "apple_mobile_watch": ("ios", "ipados", "watchos"),
    "android": ("android",),
    "macos": ("macos",),
    "windows": ("windows",),
    "linux": ("linux",),
    "vscode": ("vscode",),
    "browser": ("browser",),
    "web": ("web",),
}
PLATFORM_TO_GROUP = {
    platform: group
    for group, platforms in PLATFORM_GROUPS.items()
    for platform in platforms
}
PLATFORM_MEMBERSHIP_COUNT = sum(len(platforms) for platforms in PLATFORM_GROUPS.values())
if set(PLATFORM_TO_GROUP) != PLATFORMS or len(PLATFORM_TO_GROUP) != PLATFORM_MEMBERSHIP_COUNT:
    raise RuntimeError("PLATFORM_GROUPS must cover every supported platform exactly once")


def project_display_groups(project: dict) -> set[str]:
    """Return catalog sections for a project while keeping its platform list intact."""
    if project.get("archived") is True:
        return {"archived"}
    if project.get("project_form") == "vscode_extension":
        return {"vscode"}
    return {
        PLATFORM_TO_GROUP[platform]
        for platform in project.get("platforms", [])
        if platform in PLATFORM_TO_GROUP
    }


SOURCE_STATUSES = {
    "open_source",
    "public_source_unlicensed",
    "not_public",
    "not_applicable",
}
READINESS = {"ready", "setup_required", "experimental"}
ACTION_KINDS = {
    "app_store",
    "google_play",
    "marketplace",
    "browser_store",
    "demo",
    "website",
    "repository",
}
FEEDBACK_KINDS = {
    "support",
    "issues",
    "discussions",
}
STORE_PLATFORMS = {
    "app_store": {"ios", "ipados", "macos", "watchos"},
    "google_play": {"android"},
    "marketplace": {"vscode"},
    "browser_store": {"browser"},
}
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ICON_PATH = re.compile(r"^/assets/projects/[a-z0-9-]+\.(?:png|jpe?g|webp|svg)$", re.IGNORECASE)
MAILTO = re.compile(r"^mailto:[^\s@?]+@[^\s@?]+\.[^\s@?]+(?:\?[^\s]*)?$", re.IGNORECASE)


def _is_https_url(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlparse(value.strip())
    except ValueError:
        return False
    return parsed.scheme == "https" and bool(parsed.netloc)


def _is_feedback_url(value: object, kind: object) -> bool:
    return _is_https_url(value) or (
        kind == "support" and isinstance(value, str) and bool(MAILTO.fullmatch(value.strip()))
    )


def _validate_bilingual(value: object, field: str, errors: list[str], context: str) -> None:
    if not isinstance(value, dict):
        errors.append(f"{context}: {field} must include zh and en text")
        return
    for locale in ("zh", "en"):
        content = value.get(locale)
        if not isinstance(content, str) or not content.strip():
            errors.append(f"{context}: {field} is missing {locale} text")


def _validate_labeled_url(
    item: object,
    *,
    field: str,
    kinds: set[str],
    errors: list[str],
    context: str,
) -> dict:
    if not isinstance(item, dict):
        errors.append(f"{context}: {field} entry must be an object")
        return {}
    if item.get("kind") not in kinds:
        errors.append(f"{context}: unsupported {field} kind {item.get('kind')!r}")
    urls_by_locale = item.get("url_by_locale")
    if urls_by_locale is None:
        valid_url = (
            _is_feedback_url(item.get("url"), item.get("kind"))
            if field == "feedback"
            else _is_https_url(item.get("url"))
        )
        if not valid_url:
            suffix = " or a verified support email" if field == "feedback" else ""
            errors.append(f"{context}: {field} URL must use HTTPS{suffix}")
    else:
        if item.get("url") is not None:
            errors.append(f"{context}: {field} must provide either url or url_by_locale, not both")
        if not isinstance(urls_by_locale, dict) or set(urls_by_locale) != {"zh", "en"}:
            errors.append(f"{context}: {field} url_by_locale must include exactly zh and en URLs")
        else:
            for locale in ("zh", "en"):
                valid_url = (
                    _is_feedback_url(urls_by_locale[locale], item.get("kind"))
                    if field == "feedback"
                    else _is_https_url(urls_by_locale[locale])
                )
                if not valid_url:
                    suffix = " or a verified support email" if field == "feedback" else ""
                    errors.append(f"{context}: {field} {locale} URL must use HTTPS{suffix}")
    _validate_bilingual(item.get("label"), f"{field} label", errors, context)
    return item


def validate_catalog(catalog: dict) -> list[str]:
    """Return actionable validation errors; an empty list means renderable."""
    errors: list[str] = []
    if not isinstance(catalog, dict):
        return ["catalog must be an object"]
    if catalog.get("schema_version") != 1:
        errors.append("catalog schema_version must be 1")
    projects = catalog.get("projects")
    if not isinstance(projects, list):
        return errors + ["catalog projects must be a list"]

    seen_ids: set[str] = set()
    for index, project in enumerate(projects):
        context = f"project[{index}]"
        if not isinstance(project, dict):
            errors.append(f"{context} must be an object")
            continue

        project_id = project.get("id")
        if not isinstance(project_id, str) or not SLUG.fullmatch(project_id):
            errors.append(f"{context}: id must be a lowercase hyphenated slug")
        elif project_id in seen_ids:
            errors.append(f"{context}: duplicate id {project_id!r}")
        else:
            seen_ids.add(project_id)

        _validate_bilingual(project.get("name"), "name", errors, context)
        _validate_bilingual(project.get("summary"), "summary", errors, context)
        icon = project.get("icon")
        if not isinstance(icon, str) or not ICON_PATH.fullmatch(icon):
            errors.append(f"{context}: icon must be a local image path under /assets/projects/")

        if project.get("project_form") not in PROJECT_FORMS:
            errors.append(f"{context}: unsupported project_form {project.get('project_form')!r}")

        platforms = project.get("platforms")
        if not isinstance(platforms, list) or not platforms:
            errors.append(f"{context}: platforms must be a non-empty list")
            platforms = []
        else:
            for platform in platforms:
                if platform not in PLATFORMS:
                    errors.append(f"{context}: unsupported platform {platform!r}")
            if len(set(platform for platform in platforms if isinstance(platform, str))) != len(platforms):
                errors.append(f"{context}: platforms must not contain duplicates")

        source_status = project.get("source_status")
        if source_status not in SOURCE_STATUSES:
            errors.append(f"{context}: unsupported source_status {source_status!r}")
        repository_url = project.get("repository_url")
        license_name = project.get("license")
        if source_status == "open_source":
            if not _is_https_url(repository_url) or "github.com/" not in repository_url:
                errors.append(f"{context}: open_source requires a public GitHub repository URL")
            if not isinstance(license_name, str) or not license_name.strip():
                errors.append(f"{context}: open_source requires a verified license")
        elif source_status == "public_source_unlicensed":
            if not _is_https_url(repository_url) or "github.com/" not in repository_url:
                errors.append(f"{context}: public_source_unlicensed requires a public GitHub repository URL")
            if license_name:
                errors.append(f"{context}: public_source_unlicensed must not claim a license")
        elif source_status in {"not_public", "not_applicable"} and (repository_url or license_name):
            errors.append(f"{context}: {source_status} must not include repository_url or license")

        if project.get("readiness") not in READINESS:
            errors.append(f"{context}: unsupported readiness {project.get('readiness')!r}")

        for boolean_field in ("featured", "archived"):
            if project.get(boolean_field) not in (True, False, None):
                errors.append(f"{context}: {boolean_field} must be a boolean")
        if project.get("featured") is True and project.get("archived") is True:
            errors.append(f"{context}: archived projects must not be featured")

        highlights = project.get("highlights")
        if highlights is not None:
            if not isinstance(highlights, list) or not highlights:
                errors.append(f"{context}: highlights must be a non-empty list")
            else:
                for highlight_index, badge in enumerate(highlights):
                    _validate_bilingual(badge, f"highlights[{highlight_index}]", errors, context)

        related_product = project.get("related_product")
        if related_product is not None:
            if not isinstance(related_product, dict):
                errors.append(f"{context}: related_product must be an object")
            else:
                target_id = related_product.get("id")
                if not isinstance(target_id, str) or not SLUG.fullmatch(target_id):
                    errors.append(f"{context}: related_product.id must be a valid project slug")
                _validate_bilingual(related_product.get("note"), "related_product note", errors, context)

        actions = project.get("actions")
        if not isinstance(actions, list) or not actions:
            errors.append(f"{context}: at least one public action is required")
            actions = []
        primary_count = 0
        for action_index, raw_action in enumerate(actions):
            action_context = f"{context} action[{action_index}]"
            action = _validate_labeled_url(
                raw_action,
                field="action",
                kinds=ACTION_KINDS,
                errors=errors,
                context=action_context,
            )
            if not action:
                continue
            if action.get("primary") is True:
                primary_count += 1
            elif action.get("primary") not in (False, None):
                errors.append(f"{action_context}: primary must be a boolean")

            kind = action.get("kind")
            action_platforms = action.get("platforms")
            required_platforms = STORE_PLATFORMS.get(kind)
            if required_platforms and (not isinstance(action_platforms, list) or not action_platforms):
                errors.append(f"{action_context}: {kind} requires one or more platforms")
            elif action_platforms is not None:
                if not isinstance(action_platforms, list) or not action_platforms:
                    errors.append(f"{action_context}: platforms must be a non-empty list")
                else:
                    for platform in action_platforms:
                        if platform not in PLATFORMS or platform not in platforms:
                            errors.append(f"{action_context}: platform {platform!r} must match a project platform")
                        elif required_platforms and platform not in required_platforms:
                            errors.append(f"{action_context}: {kind} platform {platform!r} is incompatible")
                    if len(set(platform for platform in action_platforms if isinstance(platform, str))) != len(action_platforms):
                        errors.append(f"{action_context}: platforms must not contain duplicates")

        if primary_count != 1:
            errors.append(f"{context}: exactly one primary action is required")

        feedback_actions = project.get("feedback_actions")
        if not isinstance(feedback_actions, list) or not feedback_actions:
            errors.append(f"{context}: at least one feedback destination is required")
            feedback_actions = []
        for feedback_index, raw_feedback in enumerate(feedback_actions):
            feedback_context = f"{context} feedback[{feedback_index}]"
            feedback = _validate_labeled_url(
                raw_feedback,
                field="feedback",
                kinds=FEEDBACK_KINDS,
                errors=errors,
                context=feedback_context,
            )
            if feedback:
                feedback_platforms = feedback.get("platforms")
                if feedback_platforms is not None:
                    if not isinstance(feedback_platforms, list) or not feedback_platforms:
                        errors.append(f"{feedback_context}: platforms must be a non-empty list")
                    else:
                        for platform in feedback_platforms:
                            if platform not in PLATFORMS or platform not in platforms:
                                errors.append(f"{feedback_context}: platform {platform!r} must match a project platform")

        reviews = project.get("reviews", [])
        if not isinstance(reviews, list):
            errors.append(f"{context}: reviews must be a list")
            reviews = []
        for review_index, review in enumerate(reviews):
            review_context = f"{context} review[{review_index}]"
            if not isinstance(review, dict):
                errors.append(f"{review_context} must be an object")
                continue
            review_platforms = review.get("platforms")
            if not isinstance(review_platforms, list) or not review_platforms:
                errors.append(f"{review_context}: platforms must be a non-empty list")
            else:
                for platform in review_platforms:
                    if platform not in PLATFORMS or platform not in platforms:
                        errors.append(f"{review_context}: platform {platform!r} must match a project platform")
                if len(set(platform for platform in review_platforms if isinstance(platform, str))) != len(review_platforms):
                    errors.append(f"{review_context}: platforms must not contain duplicates")
            if not isinstance(review.get("source_label"), str) or not review["source_label"].strip():
                errors.append(f"{review_context}: source_label is required")
            if review.get("author") is not None and (
                not isinstance(review.get("author"), str) or not review["author"].strip()
            ):
                errors.append(f"{review_context}: author must be a non-empty string")
            if not _is_https_url(review.get("source_url")):
                errors.append(f"{review_context}: source_url must use HTTPS")
            if not isinstance(review.get("quote"), str) or not review["quote"].strip():
                errors.append(f"{review_context}: quote is required")
            elif review.get("language") == "en" and len(review["quote"].split()) > 25:
                errors.append(f"{review_context}: English quote must be no longer than 25 words")
            if review.get("language") not in {"zh-Hans", "en"}:
                errors.append(f"{review_context}: language must be zh-Hans or en")
            try:
                date.fromisoformat(review.get("published_at", ""))
            except (TypeError, ValueError):
                errors.append(f"{review_context}: published_at must be an ISO date")
            rating = review.get("rating")
            if rating is not None and (not isinstance(rating, int) or not 1 <= rating <= 5):
                errors.append(f"{review_context}: rating must be an integer from 1 to 5")
            if review.get("context_note") is not None:
                _validate_bilingual(review.get("context_note"), "review context_note", errors, review_context)

        evidence = project.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{context}: at least one evidence entry is required")
            continue
        for evidence_index, item in enumerate(evidence):
            evidence_context = f"{context} evidence[{evidence_index}]"
            if not isinstance(item, dict) or not _is_https_url(item.get("url")):
                errors.append(f"{evidence_context}: URL must use HTTPS")
                continue
            try:
                date.fromisoformat(item.get("verified_at", ""))
            except (TypeError, ValueError):
                errors.append(f"{evidence_context}: verified_at must be an ISO date")

    for index, project in enumerate(projects):
        if isinstance(project, dict) and isinstance(project.get("related_product"), dict):
            target_id = project["related_product"].get("id")
            if isinstance(target_id, str) and target_id not in seen_ids:
                errors.append(f"project[{index}]: related_product.id {target_id!r} does not exist in catalog")

    return errors


def main() -> int:
    catalog_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/projects.json")
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"Could not read catalog {catalog_path}: {error}", file=sys.stderr)
        return 2

    errors = validate_catalog(catalog)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"Catalog validation failed: {len(errors)} error(s)")
        return 1
    print(f"Catalog validation passed: {len(catalog['projects'])} project(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
