"""Tests for PLAY AROUND CUT (Backlog B-15).

The app makes a short clip of the original video: CUT_CLIP_PADDING
seconds before the cut to CUT_CLIP_PADDING seconds after it.
These tests check the clip times and the FFmpeg command.
They do not run FFmpeg.
"""

import unittest

from FamilySafeCutter import CUT_CLIP_PADDING

from .helpers import make_app


class CutClipRangeTests(unittest.TestCase):

    def test_padding_is_three_seconds(self):
        self.assertEqual(CUT_CLIP_PADDING, 3.0)

    def test_normal_cut(self):
        app = make_app(duration=100)
        self.assertEqual(app.cut_clip_range((10, 20)), (7.0, 23.0))

    def test_clip_does_not_start_before_zero(self):
        app = make_app(duration=100)
        self.assertEqual(app.cut_clip_range((1, 5)), (0.0, 8.0))

    def test_clip_does_not_end_after_the_video(self):
        app = make_app(duration=100)
        self.assertEqual(app.cut_clip_range((90, 99)), (87.0, 100.0))

    def test_cut_of_the_whole_video(self):
        app = make_app(duration=60)
        self.assertEqual(app.cut_clip_range((0, 60)), (0.0, 60.0))

    def test_unknown_duration_does_not_clamp_the_end(self):
        app = make_app(duration=0)
        self.assertEqual(app.cut_clip_range((10, 20)), (7.0, 23.0))

    def test_other_cuts_are_ignored(self):
        # The clip shows the original video, so a near cut
        # does not change the clip.
        app = make_app(cuts=[(10, 20), (21, 25)], duration=100)
        self.assertEqual(app.cut_clip_range((10, 20)), (7.0, 23.0))

    def test_other_padding(self):
        app = make_app(duration=100)
        self.assertEqual(
            app.cut_clip_range((10, 20), padding=5), (5.0, 25.0)
        )


class BuildCutClipCommandTests(unittest.TestCase):

    def make(self, audio_streams):
        app = make_app(duration=100)
        app.input_file = "C:/Videos/in put.mkv"
        app.audio_streams = audio_streams
        return app.build_cut_clip_command(
            "ffmpeg.exe", 7.0, 23.5, "C:/Temp/clip.mp4"
        )

    def value_after(self, command, option):
        return command[command.index(option) + 1]

    def test_program_first_and_output_last(self):
        command = self.make([{"index": 1}])
        self.assertEqual(command[0], "ffmpeg.exe")
        self.assertEqual(command[-2:], ["-y", "C:/Temp/clip.mp4"])

    def test_fast_seek_before_the_input(self):
        command = self.make([{"index": 1}])
        self.assertLess(command.index("-ss"), command.index("-i"))
        self.assertEqual(self.value_after(command, "-ss"), "7.000")
        self.assertEqual(self.value_after(command, "-i"), "C:/Videos/in put.mkv")

    def test_only_one_input_and_options_after_it(self):
        command = self.make([{"index": 1}])
        self.assertEqual(command.count("-i"), 1)
        input_position = command.index("-i")
        for option in ("-t", "-map", "-vf", "-c:v"):
            self.assertGreater(command.index(option), input_position)

    def test_length_is_clip_end_minus_clip_start(self):
        command = self.make([{"index": 1}])
        self.assertEqual(self.value_after(command, "-t"), "16.500")

    def test_maps_video_and_first_audio_stream(self):
        command = self.make([{"index": 2}, {"index": 3}])
        maps = [
            command[i + 1]
            for i, item in enumerate(command)
            if item == "-map"
        ]
        self.assertEqual(maps, ["0:v:0", "0:2"])
        self.assertIn("aac", command)
        self.assertNotIn("-an", command)

    def test_no_audio_streams_gives_an(self):
        command = self.make([])
        self.assertIn("-an", command)
        self.assertNotIn("aac", command)

    def test_no_subtitles_or_data(self):
        command = self.make([{"index": 1}])
        self.assertIn("-sn", command)
        self.assertIn("-dn", command)


if __name__ == "__main__":
    unittest.main()
