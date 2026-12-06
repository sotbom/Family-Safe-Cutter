"""Tests for the in-app player helpers (Backlog B-27).

The app controls mpv.exe with JSON commands on a named pipe.
These tests check the pure helpers: the mpv command line, the JSON
commands, the C key logic, the cut under the playhead, and the red
overlay. They do not start mpv.
"""

import json
import unittest

from .helpers import make_app

from FamilySafeCutter import FamilySafeCutter


class BuildIpcCommandTests(unittest.TestCase):

    def test_one_json_line(self):
        data = FamilySafeCutter.build_ipc_command(["cycle", "pause"], 7)
        self.assertTrue(data.endswith(b"\n"))
        self.assertEqual(data.count(b"\n"), 1)
        self.assertEqual(
            json.loads(data),
            {"command": ["cycle", "pause"], "request_id": 7},
        )

    def test_named_arguments(self):
        command = {"name": "osd-overlay", "id": 1, "format": "none"}
        data = FamilySafeCutter.build_ipc_command(command, 3)
        self.assertEqual(json.loads(data)["command"], command)

    def test_windows_path_with_spaces_and_unicode(self):
        path = "C:\\My Videos\\Fête 2026.mkv"
        data = FamilySafeCutter.build_ipc_command(["loadfile", path], 1)
        self.assertEqual(json.loads(data.decode("utf-8"))["command"][1], path)


class CoalesceCommandsTests(unittest.TestCase):

    def coalesce(self, commands):
        return FamilySafeCutter.coalesce_player_commands(commands)

    def test_keeps_only_last_seek(self):
        commands = [
            ["seek", "1.000", "absolute+keyframes"],
            ["seek", "2.000", "absolute+keyframes"],
            ["seek", "3.000", "absolute+exact"],
        ]
        self.assertEqual(self.coalesce(commands), [commands[-1]])

    def test_other_commands_keep_their_order(self):
        commands = [
            ["seek", "1.000", "absolute"],
            ["cycle", "pause"],
            {"name": "osd-overlay"},
            ["seek", "2.000", "absolute"],
        ]
        self.assertEqual(
            self.coalesce(commands),
            [commands[1], commands[2], commands[3]],
        )

    def test_no_seek_or_one_seek_does_not_change(self):
        commands = [["frame-step"], ["seek", "1.000", "absolute"]]
        self.assertEqual(self.coalesce(commands), commands)
        self.assertEqual(self.coalesce([]), [])


class NextCutMarkTests(unittest.TestCase):

    def test_first_press_sets_start(self):
        self.assertEqual(
            FamilySafeCutter.next_cut_mark(None, 12.5), ("start", 12.5)
        )

    def test_second_press_makes_the_cut(self):
        self.assertEqual(
            FamilySafeCutter.next_cut_mark(12.5, 20.0),
            ("cut", (12.5, 20.0)),
        )

    def test_end_before_start_is_ignored(self):
        self.assertEqual(
            FamilySafeCutter.next_cut_mark(12.5, 10.0), ("ignore", 12.5)
        )

    def test_end_equal_to_start_is_ignored(self):
        self.assertEqual(
            FamilySafeCutter.next_cut_mark(12.5, 12.5), ("ignore", 12.5)
        )

    def test_start_at_zero_is_a_real_start(self):
        # 0.0 is a valid start, not "no start".
        self.assertEqual(
            FamilySafeCutter.next_cut_mark(0.0, 1.0), ("cut", (0.0, 1.0))
        )


class CutAtTests(unittest.TestCase):

    def setUp(self):
        self.app = make_app(cuts=[(10, 20), (30, 40)], duration=100)

    def test_inside_a_cut(self):
        self.assertEqual(self.app.cut_at(15), 0)
        self.assertEqual(self.app.cut_at(35), 1)

    def test_start_is_inside_end_is_outside(self):
        self.assertEqual(self.app.cut_at(10), 0)
        self.assertIsNone(self.app.cut_at(20))

    def test_outside_all_cuts(self):
        self.assertIsNone(self.app.cut_at(5))
        self.assertIsNone(self.app.cut_at(25))
        self.assertIsNone(self.app.cut_at(99))

    def test_no_position(self):
        self.assertIsNone(self.app.cut_at(None))


class PlayerCommandLineTests(unittest.TestCase):

    def test_pipe_name(self):
        self.assertEqual(
            FamilySafeCutter.player_pipe_name(1234),
            "\\\\.\\pipe\\familysafecutter-1234",
        )

    def test_command_line(self):
        command = FamilySafeCutter.build_player_command(
            "mpv.exe", 5678, "\\\\.\\pipe\\x"
        )
        self.assertEqual(command[0], "mpv.exe")
        self.assertIn("--wid=5678", command)
        self.assertIn("--input-ipc-server=\\\\.\\pipe\\x", command)
        # The app handles all keys; mpv must not.
        self.assertIn("--input-default-bindings=no", command)
        self.assertIn("--input-vo-keyboard=no", command)
        # The user's own mpv.conf must not change the player.
        self.assertIn("--no-config", command)
        self.assertIn("--pause", command)
        self.assertIn("--hr-seek=yes", command)
        self.assertIn("--sid=1", command)


class CutOverlayTests(unittest.TestCase):

    def test_overlay_command(self):
        app = make_app(cuts=[(10, 20), (65, 70.5)], duration=100)
        command = app.build_cut_overlay(1, 1000, 480)
        self.assertEqual(command["name"], "osd-overlay")
        self.assertEqual(command["format"], "ass-events")
        self.assertEqual((command["res_x"], command["res_y"]), (1000, 480))
        self.assertIn("CUT 02", command["data"])
        self.assertIn("00:01:05.000", command["data"])
        # Red (ASS colors are BBGGRR) and partly transparent.
        self.assertIn("\\1c&H3C3CFF&", command["data"])
        self.assertIn("\\1a&HA0&", command["data"])
        self.assertIn("l 1000 0 1000 480 0 480", command["data"])

    def test_clear_overlay_uses_same_id(self):
        app = make_app(cuts=[(10, 20)], duration=100)
        self.assertEqual(
            app.clear_overlay_command()["id"],
            app.build_cut_overlay(0, 10, 10)["id"],
        )
        self.assertEqual(app.clear_overlay_command()["format"], "none")


if __name__ == "__main__":
    unittest.main()


class FrameStepTargetTests(unittest.TestCase):

    def target(self, position, fps, frames, duration=100):
        return FamilySafeCutter.frame_step_target(
            position, fps, frames, duration
        )

    def test_one_frame_forward_and_back(self):
        self.assertAlmostEqual(self.target(5.0, 25, 1), 5.04)
        self.assertAlmostEqual(self.target(5.0, 25, -1), 4.96)

    def test_uses_the_frame_grid(self):
        # 5.013 s is inside frame 125 (5.000 s) at 25 fps.
        self.assertAlmostEqual(self.target(5.013, 25, 1), 5.04)

    def test_ntsc_frame_rate(self):
        fps = 24000 / 1001
        self.assertAlmostEqual(self.target(0.0, fps, 1), 1001 / 24000)
        self.assertAlmostEqual(self.target(10 * 1001 / 24000, fps, -1),
                               9 * 1001 / 24000)

    def test_not_before_zero_or_after_the_end(self):
        self.assertEqual(self.target(0.0, 25, -1), 0.0)
        self.assertEqual(self.target(9.99, 25, 5, duration=10), 10)

    def test_unknown_fps_uses_25(self):
        self.assertAlmostEqual(self.target(1.0, None, 1), 1.04)


class WindowLayoutTests(unittest.TestCase):

    def test_tall_screen(self):
        self.assertEqual(FamilySafeCutter.window_layout(1440), (980, 480))

    def test_1080p_at_125_percent(self):
        # 1920 x 1080 at 125 % scaling is 1536 x 960 for the app.
        self.assertEqual(FamilySafeCutter.window_layout(960), (890, 400))

    def test_small_screen_keeps_minimum(self):
        self.assertEqual(FamilySafeCutter.window_layout(700), (680, 400))

    def test_player_is_larger_than_before(self):
        # The old frame preview was 350 px high.
        for height in (700, 960, 1080, 1440):
            self.assertGreater(FamilySafeCutter.window_layout(height)[1], 350)


class ResumeCommandTests(unittest.TestCase):

    def test_loads_paused_at_position(self):
        command = FamilySafeCutter.build_resume_command(
            "C:\Videos\film.mkv", 12.32
        )
        self.assertEqual(command["name"], "loadfile")
        self.assertEqual(command["url"], "C:\Videos\film.mkv")
        self.assertEqual(command["flags"], "replace")
        self.assertEqual(command["options"], "start=12.320000,pause=yes")

    def test_negative_position_becomes_zero(self):
        command = FamilySafeCutter.build_resume_command("a.mkv", -1.0)
        self.assertEqual(command["options"], "start=0.000000,pause=yes")
