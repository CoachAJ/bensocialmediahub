import unittest

from src.delivery_ledger import delivery_key, get_delivery_record, record_delivery


class DeliveryLedgerTests(unittest.TestCase):
    def test_delivery_key_is_stable_and_channel_specific(self):
        first = delivery_key("podcast", "episode-1", "clip-0", "channel-1")
        same = delivery_key("podcast", "episode-1", "clip-0", "channel-1")
        other_channel = delivery_key("podcast", "episode-1", "clip-0", "channel-2")

        self.assertEqual(first, same)
        self.assertNotEqual(first, other_channel)

    def test_queued_delivery_is_retrievable(self):
        manifest = {"delivery_ledger": {}}
        record_delivery(
            manifest,
            "podcast",
            "episode-1",
            "clip-0",
            "channel-1",
            "queued",
            "post-1",
        )

        delivery = get_delivery_record(
            manifest,
            "podcast",
            "episode-1",
            "clip-0",
            "channel-1",
        )
        self.assertEqual(delivery["status"], "queued")
        self.assertEqual(delivery["post_id"], "post-1")
        self.assertEqual(delivery["channel_id"], "channel-1")

    def test_unknown_delivery_can_be_held_for_reconciliation(self):
        manifest = {}
        record_delivery(
            manifest,
            "drive-short",
            "file-1",
            "short",
            "channel-1",
            "unknown",
        )

        delivery = get_delivery_record(
            manifest,
            "drive-short",
            "file-1",
            "short",
            "channel-1",
        )
        self.assertEqual(delivery["status"], "unknown")

    def test_failed_state_is_not_recorded_as_a_success(self):
        with self.assertRaises(ValueError):
            record_delivery({}, "podcast", "episode-1", "clip-0", "channel-1", "failed")


if __name__ == "__main__":
    unittest.main()
