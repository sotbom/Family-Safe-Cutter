"""Tests for a click on a cut in the 03 // CUTS list (version 3.2).

The selected cut is highlighted on the timeline, and the player
moves (paused) to the start of the cut. Fake objects are used,
so no window opens and no mpv starts.
"""

import unittest

from .helpers import make_app


class FakeList:

    def __init__(self, selection):
        self.selection = tuple(selection)

    def curselection(self):
        return self.selection


class FakeVar:

    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


def make(selection, player_ready=True):

    app = make_app(cuts=[(10.0, 20.0), (60.5, 75.0)], duration=100.0)
    app.cut_list = FakeList(selection)
    app.status_var = FakeVar()
    app.player_ready = player_ready
    app.player_position = None
    app.log = []
    app.draw_timeline = lambda: app.log.append("timeline")
    app.draw_playhead = lambda: app.log.append("playhead")
    app.player_command = lambda command: app.log.append(command)
    app.player_seek = lambda seconds, exact=True: app.log.append(
        ("seek", seconds)
    )
    app.request_preview = lambda seconds: app.log.append(
        ("preview", seconds)
    )
    return app


class CutSelectTests(unittest.TestCase):

    def test_player_moves_to_cut_start_paused(self):
        app = make([1])
        app.on_cut_selected()
        self.assertEqual(app.selected_cut, 1)
        self.assertIn(["set_property", "pause", True], app.log)
        self.assertIn(("seek", 60.5), app.log)
        self.assertEqual(app.player_position, 60.5)
        self.assertIn("timeline", app.log)
        self.assertTrue(app.status_var.value.startswith("CUT 02 SELECTED"))

    def test_without_player_shows_preview_at_cut_start(self):
        app = make([0], player_ready=False)
        app.on_cut_selected()
        self.assertEqual(app.selected_cut, 0)
        self.assertIn(("preview", 10.0), app.log)

    def test_no_selection_removes_highlight(self):
        app = make([])
        app.selected_cut = 1
        app.on_cut_selected()
        self.assertIsNone(app.selected_cut)
        self.assertEqual(app.log, ["timeline"])

    def test_selection_past_the_list_is_ignored(self):
        app = make([5])
        app.on_cut_selected()
        self.assertIsNone(app.selected_cut)
        self.assertNotIn(("seek", 60.5), app.log)


if __name__ == "__main__":
    unittest.main()
