"""Tests for ADD SUBTITLE (B-41).

ADD SUBTITLE puts a corrected .srt, made for the ORIGINAL video,
into a video that the app cut. It reads the stored cut list, moves
the subtitle times with the export's retime_srt, and copies all
streams (no re-encode).
"""

import os
import tempfile
import unittest

from .helpers import make_app

from FamilySafeCutter import FamilySafeCutter  # noqa: E402

F = FamilySafeCutter


def record(cuts, duration):
    return F.parse_cut_record(
        F.cut_record_to_json(F.build_cut_record(cuts, duration, "x.mkv"))
    )


class DecodeSrtTests(unittest.TestCase):

    TEXT = "1\n00:00:01,000 --> 00:00:02,000\nÄrger über Café\n"

    def test_utf8_with_bom(self):
        data = b"\xef\xbb\xbf" + self.TEXT.encode("utf-8")
        self.assertEqual(F.decode_srt_bytes(data), (self.TEXT, "utf-8-sig"))

    def test_utf8(self):
        data = self.TEXT.encode("utf-8")
        self.assertEqual(F.decode_srt_bytes(data), (self.TEXT, "utf-8"))

    def test_cp1252(self):
        data = self.TEXT.encode("cp1252")
        self.assertEqual(F.decode_srt_bytes(data), (self.TEXT, "cp1252"))

    def test_utf16_with_bom(self):
        data = self.TEXT.encode("utf-16")
        self.assertEqual(F.decode_srt_bytes(data), (self.TEXT, "utf-16"))


class SmallHelperTests(unittest.TestCase):

    def test_count_cues(self):
        text = ("1\n00:00:01,000 --> 00:00:02,000\nA\n\n"
                "2\n00:00:03,000 --> 00:00:04,000\nB\n")
        self.assertEqual(F.count_srt_cues(text), 2)
        self.assertEqual(F.count_srt_cues(""), 0)

    def test_language_code(self):
        self.assertEqual(F.normalize_language_code(" ENG "), "eng")
        for bad in ("", "en", "engl", "e1g", None, "äää"):
            with self.subTest(bad=bad):
                self.assertEqual(F.normalize_language_code(bad), "")

    def test_default_output(self):
        self.assertEqual(
            F.default_add_subtitle_output(r"D:\v\film-fs.mkv"),
            r"D:\v\film-fs-sub.mkv",
        )
        self.assertEqual(
            F.default_add_subtitle_output(r"D:\v\film.mp4"),
            r"D:\v\film-sub.mp4",
        )

    def test_length_warning(self):
        rec = record([(10, 20)], 100)  # kept length 90 s
        self.assertEqual(F.add_subtitle_length_warning(rec, 90.4), "")
        self.assertEqual(F.add_subtitle_length_warning(rec, 0), "")
        self.assertNotEqual(F.add_subtitle_length_warning(rec, 80), "")


class CommandTests(unittest.TestCase):

    def command(self, existing=3, default=False, mp4=False):
        return F.build_add_subtitle_command(
            "ffmpeg.exe", "in.mkv", "new.srt", "out.mkv",
            existing, "eng", "Fixed", default=default, mp4_family=mp4,
        )

    def test_inputs_first_and_copy(self):
        cmd = self.command()
        inputs = [i for i, arg in enumerate(cmd) if arg == "-i"]
        self.assertEqual([cmd[i + 1] for i in inputs], ["in.mkv", "new.srt"])
        self.assertLess(max(inputs), cmd.index("-map"))
        self.assertEqual(cmd[cmd.index("-c") + 1], "copy")
        self.assertEqual(cmd[-1], "out.mkv")
        # No video or audio encoder.
        self.assertNotIn("libx264", cmd)
        self.assertNotIn("-c:v", cmd)

    def test_maps_all_streams_and_new_track(self):
        cmd = self.command()
        maps = [cmd[i + 1] for i, arg in enumerate(cmd) if arg == "-map"]
        self.assertEqual(maps, ["0", "1:0"])

    def test_new_track_index_is_existing_count(self):
        cmd = self.command(existing=3)
        self.assertEqual(cmd[cmd.index("-c:s:3") + 1], "srt")
        self.assertIn("-metadata:s:s:3", cmd)
        self.assertIn("language=eng", cmd)
        self.assertIn("title=Fixed", cmd)

    def test_mp4_uses_mov_text_and_keeps_tags(self):
        cmd = self.command(existing=0, mp4=True)
        self.assertEqual(cmd[cmd.index("-c:s:0") + 1], "mov_text")
        self.assertIn("handler_name=Fixed", cmd)
        self.assertEqual(
            cmd[cmd.index("-movflags") + 1], "+use_metadata_tags"
        )

    def test_default_removes_old_default_marks(self):
        cmd = self.command(existing=2, default=True)
        for index in (0, 1):
            position = cmd.index(f"-disposition:s:{index}")
            self.assertEqual(cmd[position + 1], "-default")
        self.assertEqual(cmd[cmd.index("-disposition:s:2") + 1], "default")

    def test_not_default_keeps_old_marks(self):
        cmd = self.command(existing=2, default=False)
        self.assertNotIn("-disposition:s:0", cmd)
        self.assertEqual(cmd[cmd.index("-disposition:s:2") + 1], "0")

    def test_keeps_global_metadata(self):
        cmd = self.command()
        self.assertEqual(cmd[cmd.index("-map_metadata") + 1], "0")


class RetimeWithRecordTests(unittest.TestCase):
    """The cut timeline of a record gives the same SRT as the export."""

    SRT = (
        "1\n00:00:05,000 --> 00:00:06,000\nBefore\n\n"
        "2\n00:00:15,000 --> 00:00:16,000\nInside cut\n\n"
        "3\n00:00:25,000 --> 00:00:26,500\nAfter\n\n"
    )

    def test_same_result_as_export(self):
        cuts = [(10.0, 20.0)]
        with tempfile.TemporaryDirectory() as folder:
            original = os.path.join(folder, "o.srt")
            from_record = os.path.join(folder, "r1.srt")
            from_export = os.path.join(folder, "r2.srt")
            with open(original, "w", encoding="utf-8") as file:
                file.write(self.SRT)

            F.cut_timeline(record(cuts, 100.0)).retime_srt(
                original, from_record)
            make_app(cuts=cuts, duration=100.0).retime_srt(
                original, from_export)

            with open(from_record, encoding="utf-8") as file:
                result = file.read()
            with open(from_export, encoding="utf-8") as file:
                self.assertEqual(result, file.read())

        self.assertEqual(
            result,
            "1\n00:00:05,000 --> 00:00:06,000\nBefore\n\n"
            "2\n00:00:15,000 --> 00:00:16,500\nAfter\n\n",
        )


if __name__ == "__main__":
    unittest.main()
