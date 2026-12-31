import unittest
from unittest.mock import patch

import main
from src.config import config


class PipelineEntryTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
