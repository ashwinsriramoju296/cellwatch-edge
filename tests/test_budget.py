import unittest

from budget import Layer, Part, budget, batch_throughput


PART = Part(name="test-part", peak_gops=1.0, sram_bytes=512 * 1024, dram_bps=3.2e9)

MODEL = [
    Layer("conv-stem", macs=9_000_000, weights=1_728, act_bytes=64 * 1024),
    Layer("block-a", macs=48_000_000, weights=590_000, act_bytes=128 * 1024),
    Layer("head", macs=1_000_000, weights=20_000, act_bytes=2 * 1024),
]


class BudgetTest(unittest.TestCase):
    def test_totals(self):
        r = budget(MODEL, PART)
        self.assertEqual(r.total_macs, 58_000_000)
        self.assertAlmostEqual(r.total_gops, 0.116, places=6)

    def test_weight_bytes_int8_and_int4(self):
        r8 = budget(MODEL, PART, weight_bits=8)
        r4 = budget(MODEL, PART, weight_bits=4)
        self.assertEqual(r8.weight_bytes, (611_728 * 8 + 7) // 8)
        self.assertLess(r4.weight_bytes, r8.weight_bytes)

    def test_sram_fit_flips(self):
        tight = Part("tight", peak_gops=1.0, sram_bytes=100 * 1024, dram_bps=3.2e9)
        self.assertTrue(budget(MODEL, PART).fits_sram)
        self.assertFalse(budget(MODEL, tight).fits_sram)

    def test_compute_bound_when_dram_is_fast(self):
        fast = Part("fast", peak_gops=1.0, sram_bytes=512 * 1024, dram_bps=1e12)
        self.assertEqual(budget(MODEL, fast).bound, "compute")

    def test_memory_bound_when_dram_is_slow(self):
        slow = Part("slow", peak_gops=100.0, sram_bytes=512 * 1024, dram_bps=1000.0)
        self.assertEqual(budget(MODEL, slow).bound, "memory")

    def test_latency_uses_the_slower_path(self):
        r = budget(MODEL, PART)
        self.assertAlmostEqual(max(r.compute_ms, r.memory_ms), r.compute_ms, places=6)

    def test_utilisation_is_an_assumption_and_shown(self):
        r = budget(MODEL, PART, peak_utilisation=0.5)
        self.assertIn("50%", r.notes[0])
        slow = budget(MODEL, PART, peak_utilisation=0.1)
        self.assertGreater(slow.compute_ms, r.compute_ms)

    def test_throughput(self):
        r = budget(MODEL, PART)
        self.assertAlmostEqual(batch_throughput(r, batch=4), round(4000 / r.compute_ms, 3))

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            budget([], PART)
        with self.assertRaises(ValueError):
            budget(MODEL, PART, weight_bits=16)
        with self.assertRaises(ValueError):
            budget(MODEL, PART, peak_utilisation=0)
        with self.assertRaises(ValueError):
            budget(MODEL, Part("bad", 0, 1024, 1000))
        with self.assertRaises(ValueError):
            batch_throughput(budget(MODEL, PART), batch=0)


if __name__ == "__main__":
    unittest.main()
