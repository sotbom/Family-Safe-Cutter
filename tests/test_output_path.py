"""
Tests for the output folder and file name fields
(default_output_name, build_output_path).
"""

import os
import unittest

from .helpers import FamilySafeCutter

default_name = FamilySafeCutter.default_output_name
build_path = FamilySafeCutter.build_output_path


class DefaultOutputNameTests(unittest.TestCase):

    def test_adds_fs_and_mkv(self):
        self.assertEqual(default_name(r"D:\Films\movie.mp4"), "movie-fs.mkv")

    def test_keeps_dots_and_spaces_in_the_name(self):
        self.assertEqual(
            default_name("D:/Arcane/Arcane.S01E01.720p.x264 [TGx].mkv"),
            "Arcane.S01E01.720p.x264 [TGx]-fs.mkv",
        )

    def test_no_input(self):
        self.assertEqual(default_name(""), "-fs.mkv")


class BuildOutputPathTests(unittest.TestCase):

    def test_joins_folder_and_name(self):
        self.assertEqual(
            build_path(r"D:\Films", "movie-fs.mkv"),
            (os.path.join(r"D:\Films", "movie-fs.mkv"), ""),
        )

    def test_mp4_and_mov_names_are_kept(self):
        for name in ("a.mp4", "a.MOV", "a.m4v"):
            with self.subTest(name=name):
                self.assertEqual(build_path("D:/x", name)[0], os.path.join("D:/x", name))

    def test_no_extension_gets_mkv(self):
        self.assertEqual(build_path("D:/x", "movie")[0], os.path.join("D:/x", "movie.mkv"))

    def test_unknown_extension_gets_mkv(self):
        # "Show.S01E01" has the "extension" ".S01E01": not a video type.
        self.assertEqual(
            build_path("D:/x", "Show.S01E01")[0],
            os.path.join("D:/x", "Show.S01E01.mkv"),
        )

    def test_spaces_and_end_dots_are_removed(self):
        self.assertEqual(build_path(" D:/x ", "  movie.mkv . ")[0], os.path.join("D:/x", "movie.mkv"))

    def test_empty_folder_is_an_error(self):
        path, error = build_path("  ", "movie.mkv")
        self.assertEqual(path, "")
        self.assertIn("folder", error)

    def test_empty_name_is_an_error(self):
        path, error = build_path("D:/x", "   ")
        self.assertEqual(path, "")
        self.assertIn("file name", error)

    def test_bad_characters_are_an_error(self):
        for name in ("a/b.mkv", r"a\b.mkv", "a:b.mkv", "a?.mkv", 'a".mkv', "a*.mkv", "a\tb.mkv"):
            with self.subTest(name=name):
                path, error = build_path("D:/x", name)
                self.assertEqual(path, "")
                self.assertIn("must not contain", error)


if __name__ == "__main__":
    unittest.main()
