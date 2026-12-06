"""Tests for is_mp4_family_output (Backlog B-02).

MP4, MOV and M4V files cannot store SubRip subtitles or font
attachments. The export uses "mov_text" subtitles and skips the
attachments for these files.
"""

import unittest

from .helpers import FamilySafeCutter

is_mp4_family = FamilySafeCutter.is_mp4_family_output


class IsMp4FamilyOutputTests(unittest.TestCase):

    def test_mp4_family_files(self):
        for path in [
            "C:/Videos/movie.mp4",
            "C:/Videos/movie.MP4",
            "movie.mov",
            "movie.m4v",
            "C:/My.Videos/movie - Family.Mp4",
        ]:
            with self.subTest(path=path):
                self.assertTrue(is_mp4_family(path))

    def test_other_files(self):
        for path in [
            "C:/Videos/movie.mkv",
            "movie.webm",
            "movie.avi",
            "movie.mp4.mkv",
            "C:/mp4/movie",
            "",
            None,
        ]:
            with self.subTest(path=path):
                self.assertFalse(is_mp4_family(path))


if __name__ == "__main__":
    unittest.main()
