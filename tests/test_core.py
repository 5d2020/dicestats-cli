import unittest

from dicestats.core import (
    DiceError,
    build_report,
    parse_spec,
    render_histogram,
    roll_many,
    summarize,
    tally,
)


class ParseSpecTest(unittest.TestCase):
    def test_plain_expression(self):
        self.assertEqual(parse_spec("3d6"), (3, 6))

    def test_missing_count_defaults_to_one(self):
        self.assertEqual(parse_spec("d20"), (1, 20))

    def test_upper_case_and_spaces(self):
        self.assertEqual(parse_spec(" 2D8 "), (2, 8))

    def test_missing_separator(self):
        with self.assertRaises(DiceError):
            parse_spec("6")

    def test_zero_dice(self):
        with self.assertRaises(DiceError):
            parse_spec("0d6")

    def test_single_face_die(self):
        with self.assertRaises(DiceError):
            parse_spec("2d1")

    def test_too_many_dice(self):
        with self.assertRaises(DiceError):
            parse_spec("101d6")

    def test_too_many_sides(self):
        with self.assertRaises(DiceError):
            parse_spec("1d1001")


class RollTest(unittest.TestCase):
    def test_seed_repeats(self):
        first = roll_many(3, 6, 200, seed=7)
        second = roll_many(3, 6, 200, seed=7)
        self.assertEqual(first, second)

    def test_totals_stay_in_range(self):
        totals = roll_many(3, 6, 500, seed=11)
        self.assertEqual(len(totals), 500)
        self.assertGreaterEqual(min(totals), 3)
        self.assertLessEqual(max(totals), 18)

    def test_zero_rolls(self):
        with self.assertRaises(DiceError):
            roll_many(1, 6, 0, seed=1)


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.totals = [3, 3, 4, 5, 5, 5, 18]

    def test_tally_sorted(self):
        self.assertEqual(tally(self.totals), {3: 2, 4: 1, 5: 3, 18: 1})

    def test_summary_values(self):
        summary = summarize(self.totals)
        self.assertEqual(summary["min"], 3)
        self.assertEqual(summary["max"], 18)
        self.assertEqual(summary["median"], 5.0)

    def test_empty_summary(self):
        with self.assertRaises(DiceError):
            summarize([])

    def test_histogram_has_one_line_per_face(self):
        lines = render_histogram(tally(self.totals), width=10).splitlines()
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith("  3 |"))

    def test_histogram_without_data(self):
        self.assertEqual(render_histogram({}), "(no rolls)")

    def test_report_shape(self):
        report = build_report("3d6", self.totals)
        self.assertEqual(report["spec"], "3d6")
        self.assertEqual(report["counts"][5], 3)
