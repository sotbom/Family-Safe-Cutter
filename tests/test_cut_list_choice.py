"""Tests for the cut list checkbox and the preview folder (version 4.0).

The user chooses if the export also writes "<video>.fscuts.json".
The EXPORT COMPLETE window says what happened. The PNG preview
folder is in the user's temp folder, not next to the video.
"""

import os
import tempfile
import unittest

from .helpers import make_app

import FamilySafeCutter as app_module

SUMMARY = {
    "source_duration": 100.0,
    "planned_duration": 90.0,
    "cuts": 1,
    "quality": "Balanced",
    "crf": 23,
    "export_seconds": 5.0,
}


class CutListNoteTests(unittest.TestCase):

    def test_saved(self):
        note = make_app().cut_list_note("D:/v/Movie-fs.mkv", True)
        self.assertEqual(note, "saved: Movie-fs.mkv.fscuts.json")

    def test_not_saved_by_choice(self):
        note = make_app().cut_list_note("D:/v/Movie-fs.mkv", False)
        self.assertTrue(note.startswith("not saved"))

    def test_write_error(self):
        note = make_app().cut_list_note("D:/v/a.mkv", True, "disk full")
        self.assertEqual(note, "NOT SAVED: disk full")

    def test_row_in_done_window(self):
        summary = dict(SUMMARY, cut_list="saved: a.mkv.fscuts.json")
        rows = dict(make_app().build_export_report("a.mkv", {}, 1, summary))
        self.assertEqual(rows["CUT LIST FILE"], "saved: a.mkv.fscuts.json")

    def test_no_row_without_note(self):
        rows = dict(make_app().build_export_report("a.mkv", {}, 1, SUMMARY))
        self.assertNotIn("CUT LIST FILE", rows)

    def test_help_text_names_the_file_and_add_subtitle(self):
        self.assertIn(".fscuts.json", app_module.CUT_LIST_HELP)
        self.assertIn("ADD SUBTITLE", app_module.CUT_LIST_HELP)


class PreviewFolderTests(unittest.TestCase):

    def test_preview_folder_is_in_temp(self):
        folder = make_app().preview_dir()
        self.assertEqual(
            folder,
            os.path.join(tempfile.gettempdir(), "FamilySafeCutter", "preview")
        )

    def test_no_preview_folder_next_to_video(self):
        with open(app_module.__file__, encoding="utf-8") as file:
            self.assertNotIn('".family_safe_preview"', file.read())


if __name__ == "__main__":
    unittest.main()
