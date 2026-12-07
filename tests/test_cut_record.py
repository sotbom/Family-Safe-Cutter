"""Tests for the cut record (B-41).

The export stores its cut list in the output file (tag
FAMILY_SAFE_CUTS) and in "<output>.fscuts.json". ADD SUBTITLE
reads it later to retime an .srt made for the original video.
"""

import json
import os
import tempfile
import unittest

from .helpers import make_app

from FamilySafeCutter import (  # noqa: E402
    APP_VERSION,
    CUT_RECORD_TAG,
    FamilySafeCutter,
)


def record_json(cuts=((10.0, 20.0),), duration=100.0):
    return FamilySafeCutter.cut_record_to_json(
        FamilySafeCutter.build_cut_record(
            cuts, duration, r"D:\Films\movie.mkv"
        )
    )


class CutRecordTests(unittest.TestCase):

    def test_build_record(self):
        record = FamilySafeCutter.build_cut_record(
            [(10, 20.5)], 100, r"D:\Films\movie.mkv"
        )
        self.assertEqual(record["app"], "Family-Safe-Cutter")
        self.assertEqual(record["format"], 1)
        self.assertEqual(record["version"], APP_VERSION)
        self.assertEqual(record["source"], "movie.mkv")
        self.assertEqual(record["source_duration"], 100.0)
        self.assertEqual(record["cuts"], [[10.0, 20.5]])

    def test_json_is_ascii_and_round_trips(self):
        text = FamilySafeCutter.cut_record_to_json(
            FamilySafeCutter.build_cut_record(
                [(1.25, 2.5), (40, 50)], 60.0, "Ärger.mkv"
            )
        )
        text.encode("ascii")  # no error
        record = FamilySafeCutter.parse_cut_record(text)
        self.assertEqual(record["source"], "Ärger.mkv")
        self.assertEqual(record["cuts"], [(1.25, 2.5), (40.0, 50.0)])

    def test_bad_text_gives_none(self):
        for text in (None, "", "{", "[]", "null", '"x"'):
            with self.subTest(text=text):
                self.assertIsNone(FamilySafeCutter.parse_cut_record(text))

    def test_wrong_format_gives_none(self):
        data = json.loads(record_json())
        data["format"] = 2
        self.assertIsNone(
            FamilySafeCutter.parse_cut_record(json.dumps(data))
        )

    def test_bad_cuts_give_none(self):
        for cuts in ([[5, 5]], [[-1, 2]], [[1]], [["a", 2]], None):
            data = json.loads(record_json())
            data["cuts"] = cuts
            with self.subTest(cuts=cuts):
                self.assertIsNone(
                    FamilySafeCutter.parse_cut_record(json.dumps(data))
                )

    def test_zero_duration_gives_none(self):
        data = json.loads(record_json())
        data["source_duration"] = 0
        self.assertIsNone(
            FamilySafeCutter.parse_cut_record(json.dumps(data))
        )

    def test_empty_cut_list_is_valid(self):
        record = FamilySafeCutter.parse_cut_record(record_json(cuts=()))
        self.assertEqual(record["cuts"], [])

    # ---- tag and sidecar ---------------------------------------------

    def test_tag_is_found_in_any_case(self):
        for key in (CUT_RECORD_TAG, CUT_RECORD_TAG.lower()):
            with self.subTest(key=key):
                record, origin = FamilySafeCutter.find_cut_record(
                    {"title": "x", key: record_json()}
                )
                self.assertEqual(origin, "tag")
                self.assertEqual(record["cuts"], [(10.0, 20.0)])

    def test_tag_wins_over_sidecar(self):
        record, origin = FamilySafeCutter.find_cut_record(
            {CUT_RECORD_TAG: record_json(cuts=((1, 2),))},
            record_json(cuts=((3, 4),)),
        )
        self.assertEqual(origin, "tag")
        self.assertEqual(record["cuts"], [(1.0, 2.0)])

    def test_sidecar_when_tag_missing_or_bad(self):
        for tags in ({}, None, {CUT_RECORD_TAG: "broken"}):
            with self.subTest(tags=tags):
                record, origin = FamilySafeCutter.find_cut_record(
                    tags, record_json()
                )
                self.assertEqual(origin, "sidecar")

    def test_nothing_found(self):
        self.assertEqual(
            FamilySafeCutter.find_cut_record({"title": "x"}, None),
            (None, None),
        )

    def test_sidecar_path(self):
        self.assertEqual(
            FamilySafeCutter.sidecar_path(r"D:\out\film-fs.mkv"),
            r"D:\out\film-fs.mkv.fscuts.json",
        )

    def test_write_sidecar(self):
        with tempfile.TemporaryDirectory() as folder:
            video = os.path.join(folder, "film-fs.mkv")
            error = make_app().write_cut_sidecar(video, record_json())
            self.assertEqual(error, "")
            with open(video + ".fscuts.json", encoding="utf-8") as file:
                self.assertEqual(file.read(), record_json())

    def test_write_sidecar_error_is_returned(self):
        missing = os.path.join(tempfile.gettempdir(), "no_such_dir_fs",
                               "x", "film.mkv")
        self.assertNotEqual(
            make_app().write_cut_sidecar(missing, record_json()), ""
        )

    # ---- export options ----------------------------------------------

    def test_cut_record_args_mkv(self):
        self.assertEqual(
            FamilySafeCutter.cut_record_args('{"a":1}'),
            ["-metadata", 'FAMILY_SAFE_CUTS={"a":1}'],
        )

    def test_cut_record_args_mp4_keeps_custom_tags(self):
        args = FamilySafeCutter.cut_record_args('{"a":1}', True)
        self.assertEqual(args[-2:], ["-movflags", "+use_metadata_tags"])

    def test_cut_record_args_empty(self):
        self.assertEqual(FamilySafeCutter.cut_record_args(""), [])

    # ---- timeline from a record --------------------------------------

    def test_cut_timeline_has_same_kept_segments(self):
        cuts = [(10.0, 20.0), (50.0, 55.0)]
        record = FamilySafeCutter.parse_cut_record(
            record_json(cuts=cuts, duration=100.0)
        )
        timeline = FamilySafeCutter.cut_timeline(record)
        self.assertEqual(
            timeline.calculate_kept_segments(),
            make_app(cuts=cuts, duration=100.0).calculate_kept_segments(),
        )


if __name__ == "__main__":
    unittest.main()
