"""Tests for the EXPORT COMPLETE window text (version 3.2).

build_export_report makes the rows (label, text) from the ffprobe
JSON of the new file and the facts of the export. No window opens
and no FFmpeg is needed.
"""

import os
import unittest

from .helpers import make_app

PATH = os.path.join("D:" + os.sep, "Videos", "Movie-fs.mkv")

PROBE = {
    "format": {"duration": "2290.4"},
    "streams": [
        {
            "codec_type": "video",
            "codec_name": "h264",
            "width": 1280,
            "height": 720,
            "avg_frame_rate": "24000/1001",
        },
        {
            "codec_type": "audio",
            "codec_name": "aac",
            "tags": {"language": "eng"},
        },
        {
            "codec_type": "audio",
            "codec_name": "aac",
            "tags": {"LANGUAGE": "jpn"},
        },
        {
            "codec_type": "subtitle",
            "codec_name": "subrip",
            "tags": {"language": "eng"},
        },
        {"codec_type": "attachment", "codec_name": "ttf"},
    ],
}

SUMMARY = {
    "source_duration": 2392.0,
    "planned_duration": 2290.0,
    "cuts": 5,
    "quality": "Balanced",
    "crf": 23,
    "export_seconds": 252.0,
}


class ExportReportTests(unittest.TestCase):

    def rows(self, info=PROBE, size=327_680_000, summary=SUMMARY):
        return dict(
            make_app().build_export_report(PATH, info, size, summary)
        )

    def test_file_folder_and_size(self):
        rows = self.rows()
        self.assertEqual(rows["FILE"], "Movie-fs.mkv")
        self.assertEqual(
            rows["FOLDER"], os.path.dirname(os.path.abspath(PATH))
        )
        self.assertEqual(rows["SIZE"], "312.5 MB")

    def test_length_and_removed_time(self):
        rows = self.rows()
        self.assertEqual(rows["LENGTH"], "39:52 -> 38:10")
        self.assertEqual(rows["REMOVED"], "1:42 in 5 cuts")

    def test_removed_time_agrees_with_rounded_lengths(self):
        info = {"format": {"duration": "8.52"}, "streams": []}
        summary = dict(SUMMARY, source_duration=12.02, cuts=2)
        rows = self.rows(info=info, summary=summary)
        self.assertEqual(rows["LENGTH"], "0:12 -> 0:09")
        self.assertEqual(rows["REMOVED"], "0:03 in 2 cuts")

    def test_one_cut_is_singular(self):
        summary = dict(SUMMARY, cuts=1)
        self.assertTrue(self.rows(summary=summary)["REMOVED"].endswith("1 cut"))

    def test_video_audio_subtitles(self):
        rows = self.rows()
        self.assertEqual(rows["VIDEO"], "1280x720, H264, 23.976 fps")
        self.assertEqual(rows["AUDIO"], "2 tracks (eng, jpn) AAC")
        self.assertEqual(rows["SUBTITLES"], "1 track (eng) SUBRIP")

    def test_quality_and_export_time(self):
        rows = self.rows()
        self.assertEqual(rows["QUALITY"], "Balanced (CRF 23)")
        self.assertEqual(rows["EXPORT TIME"], "4m 12s")

    def test_without_ffprobe_data_uses_planned_length(self):
        rows = self.rows(info={}, size=None)
        self.assertEqual(rows["SIZE"], "unknown")
        self.assertEqual(rows["LENGTH"], "39:52 -> 38:10")
        self.assertNotIn("VIDEO", rows)
        self.assertNotIn("AUDIO", rows)

    def test_no_subtitles(self):
        info = {"format": PROBE["format"], "streams": PROBE["streams"][:3]}
        self.assertEqual(self.rows(info=info)["SUBTITLES"], "none")


class FormatTests(unittest.TestCase):

    def test_format_clock(self):
        app = make_app()
        self.assertEqual(app.format_clock(0), "0:00")
        self.assertEqual(app.format_clock(2290.4), "38:10")
        self.assertEqual(app.format_clock(3723), "1:02:03")

    def test_format_exact_size(self):
        app = make_app()
        self.assertEqual(app.format_exact_size(1024 * 1024), "1.0 MB")
        self.assertEqual(app.format_exact_size(3 * 1024 ** 3), "3.00 GB")


if __name__ == "__main__":
    unittest.main()
