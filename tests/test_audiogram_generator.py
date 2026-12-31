import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.audiogram_generator import render_audiogram_motion_video


class AudiogramGeneratorTests(unittest.TestCase):
    def test_ffmpeg_output_uses_replacement_for_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = str(Path(temp_dir) / "clip.mp4")
            with (
                patch("src.audiogram_generator.get_media_duration_seconds", return_value=20),
                patch(
                    "src.audiogram_generator.parse_time_to_seconds",
                    side_effect=[0, 10],
                ),
                patch("src.audiogram_generator.get_font_file", return_value=None),
                patch(
                    "src.audiogram_generator.subprocess.run",
                    return_value=SimpleNamespace(returncode=0, stderr=""),
                ) as run_ffmpeg,
            ):
                render_audiogram_motion_video(
                    "audio.mp3",
                    "00:00",
                    "00:10",
                    "Show",
                    "Quote",
                    "CTA",
                    output_path,
                )

        self.assertEqual(run_ffmpeg.call_args.kwargs["encoding"], "utf-8")
        self.assertEqual(run_ffmpeg.call_args.kwargs["errors"], "replace")


if __name__ == "__main__":
    unittest.main()
