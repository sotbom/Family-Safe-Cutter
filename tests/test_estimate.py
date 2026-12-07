"""
Tests for the encoding quality presets and the expected file size
(get_crf, video_stream_info, estimate_output_bytes, format_size).
"""

import unittest

from .helpers import FamilySafeCutter, make_app

import FamilySafeCutter as app_module

estimate = FamilySafeCutter.estimate_output_bytes
stream_info = FamilySafeCutter.video_stream_info
format_size = FamilySafeCutter.format_size


class FakeVar:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class GetCrfTests(unittest.TestCase):

    def crf_for(self, quality):
        app = make_app()
        app.quality_var = FakeVar(quality)
        return app.get_crf()

    def test_presets(self):
        self.assertEqual(self.crf_for("High"), "18")
        self.assertEqual(self.crf_for("Balanced"), "23")
        self.assertEqual(self.crf_for("Low"), "28")

    def test_unknown_value_uses_balanced(self):
        self.assertEqual(self.crf_for("Very High"), "23")

    def test_default_is_balanced(self):
        self.assertEqual(app_module.DEFAULT_QUALITY, "Balanced")


class EstimateOutputBytesTests(unittest.TestCase):

    def test_no_kept_time_is_zero(self):
        self.assertEqual(estimate(0, 23, 2), 0)
        self.assertEqual(estimate(-5, 23, 2), 0)

    def test_size_grows_with_kept_time(self):
        one = estimate(60, 23, 1, 1920, 1080, 25)
        two = estimate(120, 23, 1, 1920, 1080, 25)
        self.assertAlmostEqual(two, 2 * one, delta=2)

    def test_better_quality_is_bigger(self):
        high = estimate(60, 18, 1, 1920, 1080, 25)
        balanced = estimate(60, 23, 1, 1920, 1080, 25)
        low = estimate(60, 28, 1, 1920, 1080, 25)
        self.assertGreater(high, balanced)
        self.assertGreater(balanced, low)

    def test_audio_adds_320_kbps_per_stream(self):
        none = estimate(100, 23, 0, 1920, 1080, 25)
        two = estimate(100, 23, 2, 1920, 1080, 25)
        expected = 2 * 320 * 1000 / 8 * 100 * 1.01
        self.assertAlmostEqual(two - none, expected, delta=2)

    def test_source_bitrate_limits_the_video(self):
        # A small source cannot become a big new file.
        free = estimate(60, 18, 0, 1920, 1080, 25)
        capped = estimate(60, 18, 0, 1920, 1080, 25, source_video_kbps=1000)
        self.assertLess(capped, free)
        # High (CRF 18) re-encodes to about 1.6 x the source (B-37).
        self.assertAlmostEqual(capped, 1600 * 1000 / 8 * 60 * 1.01, delta=2)

    def test_measured_720p_web_source(self):
        # B-37: Arcane E01, 1280x544, 24 fps, source video 753 kbit/s.
        # Real video bitrates: High 1172, Balanced 701, Low 421 kbit/s.
        # The estimate must be within 15 % of these.
        for crf, real_kbps in ((18, 1172), (23, 701), (28, 421)):
            with self.subTest(crf=crf):
                kbps = estimate(1000, crf, 0, 1280, 544, 24, 753) * 8 / 1e6 / 1.01
                self.assertLess(abs(kbps - real_kbps) / real_kbps, 0.15)

    def test_missing_values_use_1080p_25fps(self):
        self.assertEqual(
            estimate(60, 23, 1),
            estimate(60, 23, 1, 1920, 1080, 25),
        )

    def test_crf_as_text_works(self):
        self.assertEqual(estimate(60, "23", 1), estimate(60, 23, 1))


class VideoStreamInfoTests(unittest.TestCase):

    def test_reads_the_video_stream(self):
        info = {
            "streams": [
                {"codec_type": "audio", "bit_rate": "320000"},
                {
                    "codec_type": "video",
                    "width": 1280,
                    "height": 720,
                    "avg_frame_rate": "24000/1001",
                    "bit_rate": "4000000",
                },
            ]
        }
        result = stream_info(info)
        self.assertEqual(result["width"], 1280)
        self.assertEqual(result["height"], 720)
        self.assertAlmostEqual(result["fps"], 23.976, places=3)
        self.assertEqual(result["video_kbps"], 4000)

    def test_total_bitrate_minus_audio_when_no_video_bitrate(self):
        info = {
            "format": {"bit_rate": "5000000"},
            "streams": [
                {"codec_type": "video", "avg_frame_rate": "25/1"},
                {"codec_type": "audio", "bit_rate": "1000000"},
            ],
        }
        self.assertEqual(stream_info(info)["video_kbps"], 4000)

    def test_cover_picture_is_not_the_video(self):
        info = {
            "streams": [
                {
                    "codec_type": "video",
                    "width": 600,
                    "disposition": {"attached_pic": 1},
                },
                {"codec_type": "video", "width": 1920},
            ]
        }
        self.assertEqual(stream_info(info)["width"], 1920)

    def test_missing_values_are_none(self):
        result = stream_info({"streams": [{"codec_type": "video",
                                           "avg_frame_rate": "0/0"}]})
        self.assertEqual(
            result,
            {"width": None, "height": None, "fps": None, "video_kbps": None},
        )
        self.assertIsNone(stream_info({})["width"])


class FormatSizeTests(unittest.TestCase):

    def test_megabytes(self):
        self.assertEqual(format_size(850 * 1024 * 1024), "~850 MB")

    def test_gigabytes(self):
        self.assertEqual(format_size(int(2.4 * 1024 ** 3)), "~2.4 GB")

    def test_tiny_file_shows_one_mb(self):
        self.assertEqual(format_size(1000), "~1 MB")


if __name__ == "__main__":
    unittest.main()
