import unittest

from triage import Cell, LineAssumptions, triage_cell, triage_batch


A = LineAssumptions()


class TriageTest(unittest.TestCase):
    def test_premium_needs_long_life_and_clean_checks(self):
        v = triage_cell(Cell("c-premium", 1500, 0.02, 600, "batch-1"), A)
        self.assertEqual(v.band, "premium")
        self.assertEqual(v.action, "route to long-life allocation")

    def test_standard_inside_every_limit(self):
        v = triage_cell(Cell("c-std", 800, 0.05, 650, "batch-1"), A)
        self.assertEqual(v.band, "standard")

    def test_short_life_is_reject(self):
        v = triage_cell(Cell("c-short", 150, 0.02, 600, "batch-2"), A)
        self.assertEqual(v.band, "reject")
        self.assertIn("below line floor", v.reasons[0])

    def test_two_flags_is_reject_even_with_mid_life(self):
        v = triage_cell(Cell("c-two", 900, 0.30, 900, "batch-2"), A)
        self.assertEqual(v.band, "reject")
        self.assertEqual(len(v.reasons), 2)

    def test_one_flag_is_watch(self):
        v = triage_cell(Cell("c-watch", 900, 0.30, 600, "batch-3"), A)
        self.assertEqual(v.band, "watch")
        self.assertEqual(v.action, "stage in a shorter-duty allocation")

    def test_thresholds_are_declared_assumptions(self):
        self.assertIn("not a dataset result", A.source)
        custom = LineAssumptions(eol_cycle_low=100, eol_cycle_high=2000)
        v = triage_cell(Cell("c-short", 150, 0.02, 600, "batch-2"), custom)
        self.assertEqual(v.band, "standard")

    def test_batch_counts(self):
        cells = [
            Cell("a", 1500, 0.02, 600, "b1"),
            Cell("b", 800, 0.05, 650, "b1"),
            Cell("c", 150, 0.02, 600, "b1"),
            Cell("d", 900, 0.30, 600, "b1"),
        ]
        verdicts, counts = triage_batch(cells, A)
        self.assertEqual(len(verdicts), 4)
        self.assertEqual(counts, {"premium": 1, "standard": 1, "reject": 1, "watch": 1})

    def test_rejects_bad_cell(self):
        with self.assertRaises(ValueError):
            triage_cell(Cell("x", 0, 0.02, 600, "b"), A)
        with self.assertRaises(ValueError):
            triage_cell(Cell("x", 800, -0.1, 600, "b"), A)

    def test_verdict_is_immutable(self):
        v = triage_cell(Cell("a", 800, 0.05, 650, "b"), A)
        with self.assertRaises(Exception):
            v.band = "premium"


if __name__ == "__main__":
    unittest.main()
