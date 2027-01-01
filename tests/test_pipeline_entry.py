import unittest
import os
import sys
import tempfile
import types
import hashlib
from pathlib import Path
from unittest.mock import patch

import main
from src.config import config
from src.delivery_ledger import get_delivery_record, record_delivery


class PipelineEntryTests(unittest.TestCase):
    def test_github_summary_reports_counts_without_content_or_credentials(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary_path = Path(tmp) / "summary.md"
            with patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary_path)}):
                main.write_action_summary(
                    "podcasts",
                    "Failed",
                    work_items=1,
                    dispatch_attempts=3,
                    dispatch_successes=2,
                    error_count=1,
                )

            summary = summary_path.read_text(encoding="utf-8")

        self.assertIn("Buffer attempts: 3", summary)
        self.assertIn("Buffer queue acceptances: 2", summary)
        self.assertIn("Issues: 1", summary)
        self.assertNotIn("API_KEY", summary)

    def test_dry_run_makes_no_buffer_calls(self):
        with (
            patch.object(main, "get_buffer_profiles") as get_profiles,
            patch.object(main, "get_channel_queue_count") as queue_count,
        ):
            result = main.run_pipeline(mode="dry-run")

        self.assertEqual(result, 0)
        get_profiles.assert_not_called()
        queue_count.assert_not_called()

    def test_missing_buffer_configuration_fails_before_content_processing(self):
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", ""),
            patch.object(config, "BUFFER_ORGANIZATION_ID", ""),
            patch.object(main, "get_buffer_profiles") as get_profiles,
        ):
            result = main.run_pipeline(mode="all")

        self.assertEqual(result, 2)
        get_profiles.assert_not_called()

    def test_unverifiable_queue_fails_before_content_processing(self):
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(config, "BUFFER_PROFILE_IDS", ["channel-1"]),
            patch.object(main, "get_channel_queue_count", return_value=None) as queue_count,
        ):
            result = main.run_pipeline(mode="all")

        self.assertEqual(result, 2)
        queue_count.assert_called_once_with("channel-1")

    def test_validate_only_checks_buffer_then_exits(self):
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(config, "BUFFER_PROFILE_IDS", ["channel-1"]),
            patch.object(main, "get_channel_queue_count", return_value=3) as queue_count,
            patch.object(main, "get_buffer_profiles") as get_profiles,
        ):
            result = main.run_pipeline(mode="validate-only")

        self.assertEqual(result, 0)
        queue_count.assert_called_once_with("channel-1")
        get_profiles.assert_not_called()

    def test_validate_intake_reads_only_drive_folder_metadata(self):
        calls = {}

        class FakeFiles:
            def get(self, **kwargs):
                calls["get"] = kwargs
                return self

            def execute(self):
                return {
                    "id": "private-folder-id",
                    "name": "Pharmacist Ben Article Inbox",
                    "mimeType": "application/vnd.google-apps.folder",
                    "trashed": False,
                }

        class FakeService:
            def files(self):
                return FakeFiles()

        drive_module = types.ModuleType("src.drive_sync")
        drive_module.get_drive_service = lambda: FakeService()

        with (
            patch.object(config, "GDRIVE_ARTICLE_INBOX_FOLDER_ID", "private-folder-id"),
            patch.object(config, "GDRIVE_SERVICE_ACCOUNT_JSON", "test-service-account"),
            patch.dict(sys.modules, {"src.drive_sync": drive_module}),
            patch.object(main, "get_channel_queue_count") as queue_count,
        ):
            result = main.run_pipeline(mode="validate-intake")

        self.assertEqual(result, 0)
        self.assertEqual(
            calls["get"],
            {
                "fileId": "private-folder-id",
                "fields": "id,name,mimeType,trashed",
            },
        )
        queue_count.assert_not_called()

    def test_validate_intake_requires_folder_and_service_account(self):
        with (
            patch.object(config, "GDRIVE_ARTICLE_INBOX_FOLDER_ID", ""),
            patch.object(config, "GDRIVE_SERVICE_ACCOUNT_JSON", ""),
        ):
            result = main.run_pipeline(mode="validate-intake")

        self.assertEqual(result, 2)

    def test_validate_intake_rejects_non_folder_resource(self):
        drive_module = types.ModuleType("src.drive_sync")
        drive_module.get_drive_service = lambda: types.SimpleNamespace(
            files=lambda: types.SimpleNamespace(
                get=lambda **_kwargs: types.SimpleNamespace(
                    execute=lambda: {
                        "id": "not-a-folder",
                        "mimeType": "text/plain",
                        "trashed": False,
                    }
                )
            )
        )

        with (
            patch.object(config, "GDRIVE_ARTICLE_INBOX_FOLDER_ID", "not-a-folder"),
            patch.object(config, "GDRIVE_SERVICE_ACCOUNT_JSON", "test-service-account"),
            patch.dict(sys.modules, {"src.drive_sync": drive_module}),
        ):
            result = main.run_pipeline(mode="validate-intake")

        self.assertEqual(result, 2)

    def test_pilot_requires_explicit_approval_before_buffer_access(self):
        with (
            patch.dict(
                os.environ,
                {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "workflow_dispatch"},
            ),
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(main, "get_buffer_profiles") as get_profiles,
            patch.object(main, "get_channel_queue_count") as queue_count,
        ):
            result = main.run_pipeline(
                mode="pilot",
                pilot_text="Explore: https://pharmacistben.com/articles/new-piece/",
                pilot_approved=False,
            )

        self.assertEqual(result, 2)
        get_profiles.assert_not_called()
        queue_count.assert_not_called()

    def test_pilot_is_blocked_outside_manual_github_actions(self):
        with (
            patch.dict(
                os.environ,
                {"GITHUB_ACTIONS": "false", "GITHUB_EVENT_NAME": "schedule"},
            ),
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(main, "get_buffer_profiles") as get_profiles,
        ):
            result = main.run_pipeline(
                mode="pilot",
                pilot_text="Explore: https://pharmacistben.com/articles/new-piece/",
                pilot_approved=True,
            )

        self.assertEqual(result, 2)
        get_profiles.assert_not_called()

    def test_pilot_rejects_copy_without_one_canonical_link(self):
        with (
            patch.dict(
                os.environ,
                {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "workflow_dispatch"},
            ),
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(main, "get_buffer_profiles") as get_profiles,
        ):
            result = main.run_pipeline(
                mode="pilot",
                pilot_text="A post without the canonical link",
                pilot_channel_name="BenFuchsAcademy",
                pilot_approved=True,
            )

        self.assertEqual(result, 2)
        get_profiles.assert_not_called()

    def test_pilot_queues_one_exact_text_post_only_to_the_x_channel(self):
        text = "Explore Ben's article: https://pharmacistben.com/articles/new-piece/"
        manifest = {}
        saved_manifests = []
        drive_module = types.ModuleType("src.drive_sync")
        drive_module.load_manifest = lambda: manifest
        drive_module.save_manifest = lambda value: saved_manifests.append(value.copy())
        sheets_module = types.ModuleType("src.sheets_reporter")
        sheets_module.log_event = lambda *_args: None
        result_from_buffer = {
            "success": True,
            "status": "queued",
            "updates": [{"id": "buffer-post-1", "status": "queued"}],
            "errors": [],
        }

        with (
            patch.dict(
                os.environ,
                {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "workflow_dispatch"},
            ),
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(config, "BUFFER_PROFILE_IDS", ["x-channel", "ig-channel"]),
            patch.object(config, "BUFFER_PROFILE_MAP_JSON", '{"x-channel":"x"}'),
            patch.object(
                main,
                "get_buffer_profiles",
                return_value=[
                    {
                        "id": "x-channel",
                        "service": "twitter",
                        "formatted_username": "BenFuchsAcademy",
                    },
                    {
                        "id": "ig-channel",
                        "service": "instagram",
                        "formatted_username": "pharmacistben",
                    },
                ],
            ),
            patch.object(main, "get_channel_queue_count", return_value=0) as queue_count,
            patch.object(main, "can_schedule", return_value=True),
            patch.object(
                main, "dispatch_platform_post", return_value=result_from_buffer
            ) as dispatch,
            patch.dict(
                sys.modules,
                {
                    "src.drive_sync": drive_module,
                    "src.sheets_reporter": sheets_module,
                },
            ),
        ):
            result = main.run_pipeline(
                mode="pilot",
                pilot_text=text,
                pilot_channel_name="BenFuchsAcademy",
                pilot_approved=True,
            )

        self.assertEqual(result, 0)
        queue_count.assert_called_once_with("x-channel")
        dispatch.assert_called_once_with(
            profile_id="x-channel",
            platform_hint="x",
            caption_tiktok="",
            caption_instagram="",
            post_x=text,
            media_url="",
        )
        self.assertEqual(len(saved_manifests), 1)
        ledger_entry = get_delivery_record(
            saved_manifests[0],
            "manual-pilot",
            hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "single-text-post",
            "x-channel",
        )
        self.assertEqual(ledger_entry["status"], "queued")
        self.assertEqual(ledger_entry["post_id"], "buffer-post-1")

    def test_pilot_requires_exactly_one_mapped_x_channel(self):
        with (
            patch.dict(
                os.environ,
                {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "workflow_dispatch"},
            ),
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(config, "BUFFER_PROFILE_IDS", ["x-one", "x-two"]),
            patch.object(config, "BUFFER_PROFILE_MAP_JSON", '{"x-one":"x","x-two":"x"}'),
            patch.object(
                main,
                "get_buffer_profiles",
                return_value=[
                    {"id": "x-one", "service": "twitter"},
                    {"id": "x-two", "service": "x"},
                ],
            ),
            patch.object(main, "get_channel_queue_count") as queue_count,
            patch.object(main, "dispatch_platform_post") as dispatch,
        ):
            result = main.run_pipeline(
                mode="pilot",
                pilot_text="Explore: https://pharmacistben.com/articles/new-piece/",
                pilot_channel_name="BenFuchsAcademy",
                pilot_approved=True,
            )

        self.assertEqual(result, 2)
        queue_count.assert_not_called()
        dispatch.assert_not_called()

    def test_pilot_blocks_duplicate_copy_already_in_the_delivery_ledger(self):
        text = "Explore Ben's article: https://pharmacistben.com/articles/new-piece/"
        source_id = hashlib.sha256(text.encode("utf-8")).hexdigest()
        manifest = {}
        record_delivery(
            manifest,
            "manual-pilot",
            source_id,
            "single-text-post",
            "x-channel",
            "queued",
            "buffer-post-1",
        )
        drive_module = types.ModuleType("src.drive_sync")
        drive_module.load_manifest = lambda: manifest
        drive_module.save_manifest = lambda _value: self.fail(
            "An already queued pilot must not change the manifest."
        )
        sheets_module = types.ModuleType("src.sheets_reporter")
        sheets_module.log_event = lambda *_args: None

        with (
            patch.dict(
                os.environ,
                {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "workflow_dispatch"},
            ),
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(config, "BUFFER_PROFILE_IDS", ["x-channel"]),
            patch.object(config, "BUFFER_PROFILE_MAP_JSON", '{"x-channel":"x"}'),
            patch.object(
                main,
                "get_buffer_profiles",
                return_value=[
                    {
                        "id": "x-channel",
                        "service": "twitter",
                        "formatted_username": "BenFuchsAcademy",
                    }
                ],
            ),
            patch.object(main, "get_channel_queue_count", return_value=0),
            patch.object(main, "can_schedule") as can_schedule,
            patch.object(main, "dispatch_platform_post") as dispatch,
            patch.dict(
                sys.modules,
                {
                    "src.drive_sync": drive_module,
                    "src.sheets_reporter": sheets_module,
                },
            ),
        ):
            result = main.run_pipeline(
                mode="pilot",
                pilot_text=text,
                pilot_channel_name="BenFuchsAcademy",
                pilot_approved=True,
            )

        self.assertEqual(result, 0)
        can_schedule.assert_not_called()
        dispatch.assert_not_called()

    def test_pilot_blocks_when_expected_x_channel_name_does_not_match(self):
        with (
            patch.dict(
                os.environ,
                {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "workflow_dispatch"},
            ),
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(config, "BUFFER_PROFILE_IDS", ["x-channel"]),
            patch.object(config, "BUFFER_PROFILE_MAP_JSON", '{"x-channel":"x"}'),
            patch.object(
                main,
                "get_buffer_profiles",
                return_value=[
                    {
                        "id": "x-channel",
                        "service": "twitter",
                        "formatted_username": "BenFuchsAcademy",
                    }
                ],
            ),
            patch.object(main, "get_channel_queue_count") as queue_count,
            patch.object(main, "dispatch_platform_post") as dispatch,
        ):
            result = main.run_pipeline(
                mode="pilot",
                pilot_text="Explore: https://pharmacistben.com/articles/new-piece/",
                pilot_channel_name="WrongChannel",
                pilot_approved=True,
            )

        self.assertEqual(result, 2)
        queue_count.assert_not_called()
        dispatch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
