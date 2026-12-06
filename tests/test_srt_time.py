"""Tests for the SRT time helpers.

srt_time_to_seconds("00:01:02,500") -> 62.5
seconds_to_srt_time(62.5)           -> "00:01:02,500"
"""

import unittest

from .helpers import FamilySafeCutter

to_seconds = FamilySafeCutter.srt_time_to_seconds
to_srt = FamilySafeCutter.seconds_to_srt_time


class SrtTimeToSecondsTests(unittest.TestCase):

    def test_zero(self):
        self.assertEqual(to_seconds("00:00:00,000"), 0.0)

    def test_milliseconds(self):
        self.assertAlmostEqual(to_seconds("00:00:01,500"), 1.5)

    def test_hours_minutes_seconds(self):
        self.assertAlmostEqual(to_seconds("01:02:03,456"), 3723.456)

    def test_dot_separator_is_accepted(self):
        self.assertAlmostEqual(to_seconds("00:00:01.500"), 1.5)

    def test_spaces_are_trimmed(self):
        self.assertAlmostEqual(to_seconds("  00:00:02,250  "), 2.25)

    def test_bad_value_raises(self):
        # retime_srt catches this error and skips the block.
        with self.assertRaises(ValueError):
            to_seconds("not a time")


class SecondsToSrtTimeTests(unittest.TestCase):

    def test_zero(self):
        self.assertEqual(to_srt(0), "00:00:00,000")

    def test_simple_value(self):
        self.assertEqual(to_srt(1.5), "00:00:01,500")

    def test_hours_minutes_seconds(self):
        self.assertEqual(to_srt(3661.5), "01:01:01,500")

    def test_negative_value_becomes_zero(self):
        self.assertEqual(to_srt(-5), "00:00:00,000")

    def test_rounding_carries_into_seconds(self):
        self.assertEqual(to_srt(1.9996), "00:00:02,000")

    def test_rounding_carries_into_minutes(self):
        self.assertEqual(to_srt(59.9996), "00:01:00,000")

    def test_rounding_carries_into_hours(self):
        self.assertEqual(to_srt(3599.9999), "01:00:00,000")

    def test_long_video(self):
        self.assertEqual(to_srt(10 * 3600 + 0.001), "10:00:00,001")

    def test_round_trip(self):
        # Format, then parse again: the value must stay the same
        # to the millisecond.
        values = [0, 0.001, 0.5, 1.234, 59.999, 60, 61.001,
                  599.5, 3599.999, 3600, 7322.123, 36000.75]

        for value in values:
            with self.subTest(value=value):
                self.assertAlmostEqual(
                    to_seconds(to_srt(value)), value, places=3
                )


if __name__ == "__main__":
    unittest.main()
