"""Tests for explorer_select_command (Backlog B-11).

The OPEN FOLDER button opens Windows Explorer with the new file
selected. Explorer only understands one exact form of the command:
    explorer /select,"C:\\folder\\file.mkv"
These tests do not open Explorer.
"""

import os
import unittest

from .helpers import make_app


class ExplorerSelectCommandTests(unittest.TestCase):

    def command_for(self, path):
        return make_app().explorer_select_command(path)

    def test_starts_with_explorer_select(self):
        command = self.command_for("C:/Videos/movie.mkv")
        self.assertTrue(command.startswith('explorer /select,"'))
        self.assertTrue(command.endswith('"'))

    def test_path_is_inside_the_quotes(self):
        path = "C:/My Videos/Holiday 2026 - Family.mkv"
        command = self.command_for(path)
        expected = os.path.normpath(os.path.abspath(path))
        self.assertEqual(command, 'explorer /select,"' + expected + '"')

    def test_no_space_between_select_and_comma(self):
        command = self.command_for("C:/a.mkv")
        self.assertIn("/select,", command)
        self.assertNotIn("/select, ", command)

    @unittest.skipUnless(os.name == "nt", "Windows paths")
    def test_forward_slashes_become_backslashes(self):
        command = self.command_for("C:/My Videos/out.mkv")
        self.assertEqual(
            command, 'explorer /select,"C:\\My Videos\\out.mkv"'
        )


if __name__ == "__main__":
    unittest.main()
