"""Tests for normalize_cuts and calculate_kept_segments.

A "cut" is a part of the video to remove: (start, end) in seconds.
A "kept segment" is a part of the video that stays in the output.
"""

import unittest

from .helpers import make_app


class NormalizeCutsTests(unittest.TestCase):

    def normalize(self, cuts):
        return make_app(cuts=cuts, duration=100).normalize_cuts()

    def test_no_cuts(self):
        self.assertEqual(self.normalize([]), [])

    def test_one_cut(self):
        self.assertEqual(self.normalize([(10, 20)]), [(10, 20)])

    def test_unsorted_cuts_are_sorted(self):
        self.assertEqual(
            self.normalize([(50, 60), (10, 20)]),
            [(10, 20), (50, 60)],
        )

    def test_overlapping_cuts_merge(self):
        self.assertEqual(self.normalize([(10, 30), (20, 40)]), [(10, 40)])

    def test_touching_cuts_merge(self):
        # The end of one cut is the start of the next cut.
        self.assertEqual(self.normalize([(10, 20), (20, 30)]), [(10, 30)])

    def test_cut_inside_another_cut(self):
        self.assertEqual(self.normalize([(10, 50), (20, 30)]), [(10, 50)])

    def test_separate_cuts_stay_separate(self):
        self.assertEqual(
            self.normalize([(10, 20), (30, 40)]),
            [(10, 20), (30, 40)],
        )

    def test_chain_of_overlaps_merges_to_one(self):
        self.assertEqual(
            self.normalize([(30, 45), (10, 20), (15, 35)]),
            [(10, 45)],
        )

    def test_result_is_list_of_tuples(self):
        result = self.normalize([(10, 20), (15, 30)])
        self.assertIsInstance(result, list)
        self.assertIsInstance(result[0], tuple)

    def test_input_list_is_not_changed(self):
        app = make_app(cuts=[(10, 30), (20, 40)], duration=100)
        app.normalize_cuts()
        self.assertEqual(app.cuts, [(10, 30), (20, 40)])


class CalculateKeptSegmentsTests(unittest.TestCase):

    def kept(self, cuts, duration=100):
        return make_app(cuts=cuts, duration=duration).calculate_kept_segments()

    def test_no_cuts_keeps_whole_video(self):
        self.assertEqual(self.kept([]), [(0.0, 100)])

    def test_cut_in_middle(self):
        self.assertEqual(self.kept([(20, 40)]), [(0.0, 20), (40, 100)])

    def test_cut_at_start(self):
        self.assertEqual(self.kept([(0, 10)]), [(10, 100)])

    def test_cut_at_end(self):
        self.assertEqual(self.kept([(90, 100)]), [(0.0, 90)])

    def test_cut_covers_whole_video(self):
        self.assertEqual(self.kept([(0, 100)]), [])

    def test_two_cuts_give_three_segments(self):
        self.assertEqual(
            self.kept([(60, 70), (20, 30)]),
            [(0.0, 20), (30, 60), (70, 100)],
        )

    def test_overlapping_cuts_are_merged_first(self):
        self.assertEqual(
            self.kept([(20, 40), (30, 50)]),
            [(0.0, 20), (50, 100)],
        )

    def test_cut_past_the_end_is_clipped(self):
        self.assertEqual(self.kept([(90, 120)]), [(0.0, 90)])

    def test_output_length_is_duration_minus_cuts(self):
        app = make_app(cuts=[(10, 20), (50, 65)], duration=100)
        self.assertAlmostEqual(app.calculate_output_duration(), 75)

    @unittest.expectedFailure
    def test_cut_that_starts_after_the_end(self):
        # POSSIBLE BUG (Backlog B-22, to-verify):
        # A cut that starts after the video end makes a "kept"
        # segment that goes past the video end: (0, 120).
        # Expected: only (0, 100). The timeline may stop the user
        # from making such a cut, so the risk is low.
        self.assertEqual(self.kept([(120, 130)]), [(0.0, 100)])


if __name__ == "__main__":
    unittest.main()
