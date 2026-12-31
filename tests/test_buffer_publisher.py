import json
import unittest
from unittest.mock import patch

from src import buffer_publisher
from src.config import config


class BufferPublisherTests(unittest.TestCase):
    def test_queue_count_is_unknown_when_cli_fails(self):
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(buffer_publisher, "run_buffer_cli", return_value=(1, "", "unauthorized")),
        ):
            self.assertIsNone(buffer_publisher.get_channel_queue_count("channel-1"))

    def test_queue_count_counts_only_scheduled_posts_for_channel(self):
        response = {
            "items": [
                {"channel": {"id": "channel-1"}, "status": "scheduled"},
                {"channelId": "channel-1", "status": "sending"},
                {"channel": {"id": "channel-1"}, "status": "failed"},
                {"channel": {"id": "channel-2"}, "status": "scheduled"},
            ]
        }
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(
                buffer_publisher,
                "run_buffer_cli",
                return_value=(0, json.dumps(response), ""),
            ),
        ):
            self.assertEqual(buffer_publisher.get_channel_queue_count("channel-1"), 2)

    def test_cli_failure_does_not_create_a_draft_or_retry(self):
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(
                buffer_publisher,
                "run_buffer_cli",
                return_value=(2, "", "organization not configured"),
            ) as run_cli,
        ):
            result = buffer_publisher.schedule_via_buffer_cli(
                "channel-1",
                "Ben's original words",
                "https://example.test/clip.mp4",
                "tiktok",
            )

        self.assertFalse(result["success"])
        self.assertEqual(result["status"], "failed")
        self.assertEqual(run_cli.call_count, 1)
        self.assertNotIn("saveToDraft", run_cli.call_args.kwargs["input_str"])

    def test_draft_response_is_not_counted_as_queued(self):
        response = json.dumps({"post": {"id": "draft-1", "status": "draft"}})
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(buffer_publisher, "run_buffer_cli", return_value=(0, response, "")),
        ):
            result = buffer_publisher.schedule_via_buffer_cli("channel-1", "copy")

        self.assertFalse(result["success"])
        self.assertEqual(result["status"], "draft")

    def test_queued_response_requires_a_post_id(self):
        response = json.dumps({"post": {"id": "post-1", "status": "scheduled"}})
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", "test-key"),
            patch.object(config, "BUFFER_ORGANIZATION_ID", "test-org"),
            patch.object(buffer_publisher, "run_buffer_cli", return_value=(0, response, "")),
        ):
            result = buffer_publisher.schedule_via_buffer_cli("channel-1", "copy")

        self.assertTrue(result["success"])
        self.assertEqual(result["status"], "queued")
        self.assertEqual(result["post_id"], "post-1")

    def test_missing_credentials_never_returns_mock_success(self):
        with (
            patch.object(config, "BUFFER_ACCESS_TOKEN", ""),
            patch.object(config, "BUFFER_ORGANIZATION_ID", ""),
        ):
            result = buffer_publisher.schedule_buffer_post(["channel-1"], "copy")

        self.assertFalse(result["success"])
        self.assertEqual(result["status"], "unconfigured")


if __name__ == "__main__":
    unittest.main()
