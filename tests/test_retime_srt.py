"""Tests for retime_srt.

retime_srt reads an SRT file, removes or moves each subtitle to match the
cut video, and writes a new SRT file. Each test writes a small SRT file
into a temporary folder. Python deletes the folder after the test.
"""

import os
import tempfile
import unittest

from .helpers import make_app


def srt(*blocks):
    """Build SRT text from (number, start, end, text) tuples."""
    parts = []
    for number, start, end, text in blocks:
        parts.append(f"{number}\n{start} --> {end}\n{text}\n")
    return "\n".join(parts)


class RetimeSrtTests(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def retime(self, text, cuts=(), duration=100, raw_bytes=None):
        """Run retime_srt on 'text' and return the output text."""
        original = os.path.join(self.folder, "original.srt")
        retimed = os.path.join(self.folder, "retimed.srt")

        with open(original, "wb") as file:
            file.write(raw_bytes if raw_bytes is not None
                       else text.encode("utf-8"))

        make_app(cuts=cuts, duration=duration).retime_srt(original, retimed)

        with open(retimed, "r", encoding="utf-8") as file:
            return file.read()

    # ---- basic behaviour --------------------------------------------

    def test_no_cuts_keeps_times(self):
        text = srt(
            (1, "00:00:01,000", "00:00:02,000", "Hello"),
            (2, "00:00:05,500", "00:00:07,250", "World"),
        )
        self.assertEqual(
            self.retime(text),
            "1\n00:00:01,000 --> 00:00:02,000\nHello\n\n"
            "2\n00:00:05,500 --> 00:00:07,250\nWorld\n\n",
        )

    def test_subtitle_after_cut_moves_back(self):
        # Example from brain/02-Architecture/Subtitle-Retiming.md:
        # cut (20, 40), subtitle 45 -> 47 becomes 25 -> 27.
        text = srt((1, "00:00:45,000", "00:00:47,000", "After the cut"))
        self.assertEqual(
            self.retime(text, cuts=[(20, 40)]),
            "1\n00:00:25,000 --> 00:00:27,000\nAfter the cut\n\n",
        )

    def test_subtitle_before_cut_does_not_move(self):
        text = srt((1, "00:00:05,000", "00:00:06,000", "Before"))
        self.assertEqual(
            self.retime(text, cuts=[(20, 40)]),
            "1\n00:00:05,000 --> 00:00:06,000\nBefore\n\n",
        )

    def test_subtitle_inside_cut_is_removed(self):
        text = srt(
            (1, "00:00:05,000", "00:00:06,000", "Keep"),
            (2, "00:00:25,000", "00:00:30,000", "Remove"),
            (3, "00:00:50,000", "00:00:51,000", "Keep too"),
        )
        self.assertEqual(
            self.retime(text, cuts=[(20, 40)]),
            "1\n00:00:05,000 --> 00:00:06,000\nKeep\n\n"
            "2\n00:00:30,000 --> 00:00:31,000\nKeep too\n\n",
        )

    def test_subtitle_partly_inside_cut_is_clipped(self):
        # 18 -> 22 with cut (20, 40): only 18 -> 20 stays.
        text = srt((1, "00:00:18,000", "00:00:22,000", "Clipped"))
        self.assertEqual(
            self.retime(text, cuts=[(20, 40)]),
            "1\n00:00:18,000 --> 00:00:20,000\nClipped\n\n",
        )

    def test_subtitle_across_cut_becomes_two_blocks(self):
        # 18 -> 42 with cut (20, 40):
        #   18 -> 20 stays as 18 -> 20
        #   40 -> 42 moves to 20 -> 22
        text = srt((1, "00:00:18,000", "00:00:42,000", "Across"))
        self.assertEqual(
            self.retime(text, cuts=[(20, 40)]),
            "1\n00:00:18,000 --> 00:00:20,000\nAcross\n\n"
            "2\n00:00:20,000 --> 00:00:22,000\nAcross\n\n",
        )

    def test_two_cuts(self):
        # Cuts (10, 20) and (30, 40) remove 20 s before 55 s.
        text = srt(
            (1, "00:00:25,000", "00:00:26,000", "Middle"),
            (2, "00:00:55,000", "00:00:56,500", "End"),
        )
        self.assertEqual(
            self.retime(text, cuts=[(30, 40), (10, 20)]),
            "1\n00:00:15,000 --> 00:00:16,000\nMiddle\n\n"
            "2\n00:00:35,000 --> 00:00:36,500\nEnd\n\n",
        )

    def test_subtitle_after_video_end_is_removed(self):
        text = srt((1, "00:02:00,000", "00:02:01,000", "Too late"))
        self.assertEqual(self.retime(text, duration=100), "")

    # ---- text and file format ---------------------------------------

    def test_multi_line_text_is_kept(self):
        text = srt((1, "00:00:01,000", "00:00:02,000", "Line one\nLine two"))
        self.assertEqual(
            self.retime(text),
            "1\n00:00:01,000 --> 00:00:02,000\nLine one\nLine two\n\n",
        )

    def test_windows_line_endings(self):
        text = srt((1, "00:00:01,000", "00:00:02,000", "Hello"))
        raw = text.replace("\n", "\r\n").encode("utf-8")
        self.assertEqual(
            self.retime(None, raw_bytes=raw),
            "1\n00:00:01,000 --> 00:00:02,000\nHello\n\n",
        )

    def test_utf8_bom_and_accents(self):
        text = srt((1, "00:00:01,000", "00:00:02,000", "Café über"))
        raw = b"\xef\xbb\xbf" + text.encode("utf-8")
        self.assertEqual(
            self.retime(None, raw_bytes=raw),
            "1\n00:00:01,000 --> 00:00:02,000\nCafé über\n\n",
        )

    def test_numbers_restart_from_one(self):
        text = srt(
            (7, "00:00:01,000", "00:00:02,000", "A"),
            (9, "00:00:03,000", "00:00:04,000", "B"),
        )
        output = self.retime(text)
        self.assertTrue(output.startswith("1\n"))
        self.assertIn("\n\n2\n", output)

    def test_block_with_bad_time_is_skipped(self):
        text = (
            "1\nbad --> time\nBroken\n\n"
            "2\n00:00:01,000 --> 00:00:02,000\nGood\n"
        )
        self.assertEqual(
            self.retime(text),
            "1\n00:00:01,000 --> 00:00:02,000\nGood\n\n",
        )

    def test_empty_file_gives_empty_output(self):
        self.assertEqual(self.retime(""), "")

    # ---- known limits (found by code reading) -----------------------
    # retime_srt fails on the two raw SRT inputs below. In the app this
    # cannot happen: retime_srt only reads the SRT copy that FFmpeg
    # writes in extract_subtitle, and FFmpeg removes extra blank lines
    # and changes position tags to "{\an5}". Checked with the bundled
    # FFmpeg on 2026-12-06. The user decided not to change the
    # protected code (Backlog B-23 and B-24, closed: not reachable).
    # If retime_srt ever reads SRT files directly, fix these first.

    @unittest.expectedFailure
    def test_extra_blank_lines_between_blocks(self):
        # KNOWN LIMIT (Backlog B-23, closed: not reachable in the app):
        # Some SRT files have two blank lines between blocks.
        # The next block then starts with an empty line. Renumbering
        # writes the new number on that empty line, so the old number
        # line stays too, and the block has two number lines.
        text = (
            "1\n00:00:01,000 --> 00:00:02,000\nA\n\n\n"
            "2\n00:00:03,000 --> 00:00:04,000\nB\n"
        )
        self.assertEqual(
            self.retime(text),
            "1\n00:00:01,000 --> 00:00:02,000\nA\n\n"
            "2\n00:00:03,000 --> 00:00:04,000\nB\n\n",
        )

    @unittest.expectedFailure
    def test_time_line_with_position_tags(self):
        # KNOWN LIMIT (Backlog B-24, closed: not reachable in the app):
        # The SRT format allows position tags after the end time,
        # for example "X1:100 X2:200 Y1:10 Y2:50". The end time
        # then does not parse, and the subtitle is silently removed.
        text = (
            "1\n00:00:01,000 --> 00:00:02,000 X1:100 X2:200 Y1:10 Y2:50\n"
            "Positioned\n"
        )
        self.assertIn("Positioned", self.retime(text))


if __name__ == "__main__":
    unittest.main()
