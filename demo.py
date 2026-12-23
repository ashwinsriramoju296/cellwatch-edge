"""Run one worked example and print it. No data file is needed."""

from budget import Layer, Part, budget, batch_throughput
from triage import Cell, triage_batch

MODEL = [
    Layer("conv-stem", macs=9_000_000, weights=1_728, act_bytes=64 * 1024),
    Layer("block-a", macs=48_000_000, weights=590_000, act_bytes=128 * 1024),
    Layer("head", macs=1_000_000, weights=20_000, act_bytes=2 * 1024),
]

# Placeholder part constants: replace with the datasheet of the shipping part.
PART = Part(name="example-part", peak_gops=1.0, sram_bytes=256 * 1024, dram_bps=3.2e9)

CELLS = [
    Cell("A-001", 1500, 0.02, 600, "batch-1"),
    Cell("A-002", 800, 0.05, 650, "batch-1"),
    Cell("A-003", 150, 0.02, 600, "batch-2"),
    Cell("A-004", 900, 0.30, 600, "batch-2"),
]


def main():
    r = budget(MODEL, PART, weight_bits=8, peak_utilisation=0.35)
    print("budget:", r)
    print("int4 weight bytes:", budget(MODEL, PART, weight_bits=4).weight_bytes)
    print("throughput batch=4 per second:", batch_throughput(r, batch=4))
    verdicts, counts = triage_batch(CELLS)
    for v in verdicts:
        print(v.cell_id, v.band, "|", v.action, "|", "; ".join(v.reasons))
    print("counts:", counts)


if __name__ == "__main__":
    main()
