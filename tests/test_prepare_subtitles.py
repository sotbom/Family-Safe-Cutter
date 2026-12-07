"""Tests for prepare_subtitles: a track with no text after the cuts (B-44).

Before the fix, such a track gave an empty .srt file. FFmpeg cannot
read an empty .srt, so the whole export stopped with "Invalid data
found when processing input". Now the track is skipped.

The test replaces FFmpeg (find_ffmpeg, extract_subtitle) with a fake
that writes a small SRT file. So no FFmpeg is necessary.
"""

import os
import queue
import tempfile
import unittest

from .helpers import make_app


def srt(*cues):
    return "".join(
        f"{n}\n{start} --> {end}\n{text}\n\n"
        for n, (start, end, text) in enumerate(cues, 1)
    )


class PrepareSubtitlesTests(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def prepare(self, texts, cuts, duration=100.0):
        """texts: SRT text of each source subtitle stream."""
        app = make_app(cuts=cuts, duration=duration)
        app.ui_queue = queue.Queue()
        app.subtitle_streams = [
            {"index": 2 + n, "codec_name": "subrip",
             "tags": {"language": f"l{n:02d}"}}
            for n in range(len(texts))
        ]
        app.find_ffmpeg = lambda: "ffmpeg.exe"

        def fake_extract(ffmpeg, stream, output_path):
            with open(output_path, "w", encoding="utf-8") as file:
                file.write(texts[stream["index"] - 2])

        app.extract_subtitle = fake_extract
        prepared = app.prepare_subtitles(self.folder)
        messages = []
        while not app.ui_queue.empty():
            messages.append(app.ui_queue.get())
        return prepared, messages

    def test_track_with_text_is_kept(self):
        prepared, _ = self.prepare(
            [srt(("00:00:05,000", "00:00:06,000", "Hello"))],
            cuts=[(50, 60)],
        )
        self.assertEqual(len(prepared), 1)
        self.assertEqual(prepared[0]["stream"]["index"], 2)

    def test_track_with_no_text_after_cuts_is_skipped(self):
        prepared, messages = self.prepare(
            [
                # Only text inside the cut: nothing is left.
                srt(("00:00:55,000", "00:00:56,000", "Cut away")),
                srt(("00:00:05,000", "00:00:06,000", "Stays")),
            ],
            cuts=[(50, 60)],
        )
        self.assertEqual([p["stream"]["index"] for p in prepared], [3])
        self.assertTrue(
            any("no text after the cuts" in str(value) and "l00" in value
                for kind, value in messages if kind == "status")
        )

    def test_empty_source_track_is_skipped(self):
        prepared, _ = self.prepare([""], cuts=[(50, 60)])
        self.assertEqual(prepared, [])

    def test_srt_file_has_cues(self):
        path = os.path.join(self.folder, "a.srt")
        with open(path, "w", encoding="utf-8") as file:
            file.write("")
        app = make_app()
        self.assertFalse(app.srt_file_has_cues(path))
        self.assertFalse(app.srt_file_has_cues(path + ".missing"))
        with open(path, "w", encoding="utf-8") as file:
            file.write(srt(("00:00:01,000", "00:00:02,000", "x")))
        self.assertTrue(app.srt_file_has_cues(path))


if __name__ == "__main__":
    unittest.main()
