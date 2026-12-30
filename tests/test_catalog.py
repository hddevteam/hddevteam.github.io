import unittest

from scripts.validate_catalog import validate_catalog


def make_project(**overrides):
    project = {
        "id": "sample-app",
        "icon": "/assets/projects/sample-app.png",
        "name": {"zh": "示例应用", "en": "Sample App"},
        "summary": {"zh": "我们打造的应用，帮你完成一件事。", "en": "Our app to help you get one thing done."},
        "project_form": "mobile_app",
        "platforms": ["ios"],
        "source_status": "not_public",
        "readiness": "ready",
        "actions": [
            {
                "kind": "app_store",
                "platforms": ["ios"],
                "primary": True,
                "label": {"zh": "在 App Store 获取", "en": "Get on the App Store"},
                "url": "https://apps.apple.com/app/sample-app/id1234567890",
            }
        ],
        "feedback_actions": [
            {
                "kind": "support",
                "label": {"zh": "反馈与建议", "en": "Feedback"},
                "url": "https://example.com/support",
            }
        ],
        "evidence": [
            {"url": "https://example.com/", "verified_at": "2026-11-30"}
        ],
    }
    project.update(overrides)
    return project


class CatalogValidationTests(unittest.TestCase):
    def errors_for(self, *projects):
        return validate_catalog({"schema_version": 1, "projects": list(projects)})

    def test_rejects_duplicate_ids(self):
        errors = self.errors_for(make_project(), make_project())

        self.assertTrue(any("duplicate id" in error.lower() for error in errors))

    def test_requires_bilingual_names_and_summaries(self):
        project = make_project(summary={"zh": "有中文描述。"})

        errors = self.errors_for(project)

        self.assertTrue(any("summary" in error.lower() and "en" in error.lower() for error in errors))

    def test_open_source_requires_public_repo_and_license(self):
        project = make_project(source_status="open_source")

        errors = self.errors_for(project)

        self.assertTrue(any("open_source" in error.lower() for error in errors))

    def test_rejects_action_platform_mismatch(self):
        project = make_project(
            platforms=["ios", "android"],
            actions=[
                {
                    "kind": "google_play",
                    "platforms": ["ios"],
                    "primary": True,
                    "label": {"zh": "Google Play", "en": "Google Play"},
                    "url": "https://play.google.com/store/apps/details?id=example.app",
                }
            ],
        )

        errors = self.errors_for(project)

        self.assertTrue(any("platform" in error.lower() and "google_play" in error.lower() for error in errors))

    def test_accepts_store_action_for_each_matching_platform(self):
        project = make_project(
            platforms=["android"],
            actions=[
                {
                    "kind": "google_play",
                    "platforms": ["android"],
                    "primary": True,
                    "label": {"zh": "在 Google Play 获取", "en": "Get on Google Play"},
                    "url": "https://play.google.com/store/apps/details?id=sample.app",
                }
            ],
        )

        self.assertEqual(self.errors_for(project), [])

    def test_accepts_one_store_action_for_multiple_supported_platforms(self):
        project = make_project(
            platforms=["ios", "ipados", "watchos"],
            actions=[
                {
                    "kind": "app_store",
                    "platforms": ["ios", "ipados", "watchos"],
                    "primary": True,
                    "label": {"zh": "在 App Store 获取", "en": "Get on the App Store"},
                    "url": "https://apps.apple.com/app/sample-app/id1234567890",
                }
            ],
        )

        self.assertEqual(self.errors_for(project), [])

    def test_rejects_unsupported_project_form(self):
        project = make_project(project_form="unsupported")

        errors = self.errors_for(project)

        self.assertTrue(any("project_form" in error.lower() for error in errors))

    def test_requires_exactly_one_primary_action(self):
        project = make_project(actions=[
            {
                "kind": "app_store",
                "platforms": ["ios"],
                "primary": False,
                "label": {"zh": "在 App Store 获取", "en": "Get on the App Store"},
                "url": "https://apps.apple.com/app/sample-app/id1234567890",
            }
        ])

        errors = self.errors_for(project)

        self.assertTrue(any("primary" in error.lower() for error in errors))

    def test_rejects_non_https_action_urls(self):
        project = make_project(actions=[
            {
                "kind": "website",
                "primary": True,
                "label": {"zh": "打开网站", "en": "Open website"},
                "url": "javascript:alert(1)",
            }
        ])

        errors = self.errors_for(project)

        self.assertTrue(any("https" in error.lower() for error in errors))

    def test_requires_dated_https_evidence(self):
        project = make_project(evidence=[{"url": "http://example.com", "verified_at": "yesterday"}])

        errors = self.errors_for(project)

        self.assertTrue(any("evidence" in error.lower() for error in errors))

    def test_requires_public_try_action(self):
        project = make_project(actions=[])

        errors = self.errors_for(project)

        self.assertTrue(any("primary" in error.lower() or "action" in error.lower() for error in errors))

    def test_requires_feedback_destination(self):
        project = make_project(feedback_actions=[])

        errors = self.errors_for(project)

        self.assertTrue(any("feedback" in error.lower() for error in errors))

    def test_requires_bilingual_feedback_action_labels(self):
        project = make_project(
            feedback_actions=[
                {"kind": "support", "label": {"zh": "支持"}, "url": "https://example.com/support"}
            ]
        )

        errors = self.errors_for(project)

        self.assertTrue(any("feedback" in error.lower() and "en" in error.lower() for error in errors))

    def test_accepts_https_feedback_urls_by_locale(self):
        project = make_project(feedback_actions=[{
            "kind": "support",
            "label": {"zh": "联系支持", "en": "Contact support"},
            "url_by_locale": {"zh": "https://example.com/zh/support", "en": "https://example.com/en/support"},
        }])

        self.assertEqual(self.errors_for(project), [])

    def test_rejects_non_https_feedback_url_in_one_locale(self):
        project = make_project(feedback_actions=[{
            "kind": "support",
            "label": {"zh": "联系支持", "en": "Contact support"},
            "url_by_locale": {"zh": "https://example.com/zh/support", "en": "http://example.com/en/support"},
        }])

        errors = self.errors_for(project)

        self.assertTrue(any("feedback" in error.lower() and "https" in error.lower() for error in errors))

    def test_accepts_mailto_with_subject_query_parameters(self):
        project = make_project(feedback_actions=[{
            "kind": "support",
            "label": {"zh": "邮件反馈", "en": "Email us"},
            "url": "mailto:ming2025tech@gmail.com?subject=%5BSample-App%5D%20Feedback",
        }])

        self.assertEqual(self.errors_for(project), [])

    def test_rejects_featured_archived_conflict_and_missing_related_target(self):
        conflict = make_project(featured=True, archived=True)
        missing_related = make_project(
            related_product={"id": "unknown-product", "note": {"zh": "试试另一款", "en": "Try another"}}
        )

        self.assertTrue(any("archived" in error.lower() for error in self.errors_for(conflict)))
        self.assertTrue(any("related_product" in error.lower() for error in self.errors_for(missing_related)))

    def test_rejects_blank_review_author(self):
        project = make_project(reviews=[{
            "platforms": ["ios"],
            "author": "   ",
            "source_label": "App Store",
            "source_url": "https://apps.apple.com/app/sample-app/id1234567890",
            "rating": 5,
            "published_at": "2026-11-30",
            "language": "en",
            "quote": "Great little app.",
        }])

        errors = self.errors_for(project)

        self.assertTrue(any("author" in error.lower() for error in errors))


if __name__ == "__main__":
    unittest.main()
