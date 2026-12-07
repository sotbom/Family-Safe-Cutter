"""Tests for the subtitle track metadata of the export (B-06).

Before version 2.3 every exported subtitle track had the language
"und" and no title. Now each output track gets the language, the
title and the default mark of its source stream.
"""

import unittest

from . import helpers  # noqa: F401  (adds the repo folder to sys.path)

from FamilySafeCutter import FamilySafeCutter  # noqa: E402


def stream(index, language=None, title=None, default=0, forced=0,
           tag_case=str.lower):
    tags = {}
    if language is not None:
        tags[tag_case("language")] = language
    if title is not None:
        tags[tag_case("title")] = title
    return {
        "index": index,
        "codec_name": "subrip",
        "tags": tags,
        "disposition": {"default": default, "forced": forced},
    }


def pairs(args):
    """Turn [opt, value, opt, value ...] into a list of pairs."""
    return list(zip(args[0::2], args[1::2]))


class SubtitleMetadataTests(unittest.TestCase):

    def test_language_title_and_default(self):
        args = FamilySafeCutter.subtitle_metadata_args(
            [stream(2, "eng", "English", default=1)]
        )
        self.assertEqual(
            pairs(args),
            [
                ("-metadata:s:s:0", "language=eng"),
                ("-metadata:s:s:0", "title=English"),
                ("-disposition:s:0", "default"),
            ],
        )

    def test_missing_tags_give_und_and_no_title(self):
        args = FamilySafeCutter.subtitle_metadata_args(
            [{"index": 4, "codec_name": "subrip"}]
        )
        self.assertEqual(
            pairs(args),
            [
                ("-metadata:s:s:0", "language=und"),
                ("-disposition:s:0", "0"),
            ],
        )

    def test_output_index_counts_output_tracks(self):
        # Source stream numbers 3, 7 and 9 become output
        # subtitle tracks 0, 1 and 2.
        args = FamilySafeCutter.subtitle_metadata_args(
            [stream(3, "eng"), stream(7, "eng", "SDH"), stream(9, "ara")]
        )
        self.assertIn(("-metadata:s:s:1", "title=SDH"), pairs(args))
        self.assertIn(("-metadata:s:s:2", "language=ara"), pairs(args))
        self.assertNotIn("-metadata:s:s:3", args)

    def test_uppercase_tag_keys(self):
        args = FamilySafeCutter.subtitle_metadata_args(
            [stream(2, "cze", "Czech", tag_case=str.upper)]
        )
        self.assertIn(("-metadata:s:s:0", "language=cze"), pairs(args))
        self.assertIn(("-metadata:s:s:0", "title=Czech"), pairs(args))

    def test_forced_and_default_together(self):
        args = FamilySafeCutter.subtitle_metadata_args(
            [stream(2, "eng", default=1, forced=1)]
        )
        self.assertIn(("-disposition:s:0", "default+forced"), pairs(args))

    def test_mp4_also_sets_handler_name(self):
        args = FamilySafeCutter.subtitle_metadata_args(
            [stream(2, "eng", "SDH")], mp4_family=True
        )
        self.assertIn(("-metadata:s:s:0", "handler_name=SDH"), pairs(args))

    def test_mkv_has_no_handler_name(self):
        args = FamilySafeCutter.subtitle_metadata_args(
            [stream(2, "eng", "SDH")], mp4_family=False
        )
        self.assertFalse(any("handler_name" in arg for arg in args))

    def test_no_streams_no_args(self):
        self.assertEqual(FamilySafeCutter.subtitle_metadata_args([]), [])

    def test_blank_values_are_ignored(self):
        args = FamilySafeCutter.subtitle_track_args(0, "  ", "  ")
        self.assertEqual(
            pairs(args),
            [
                ("-metadata:s:s:0", "language=und"),
                ("-disposition:s:0", "0"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
