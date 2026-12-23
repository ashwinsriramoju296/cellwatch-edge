"""Cell triage rules for a battery-cell plant test line.

Input is the per-cell summary a test bench already holds: predicted cycle
life to 80% state of health, internal resistance delta, charge time, and the
formulation batch. Output is a band and the one action the line should take.

Every threshold below is a declared line assumption, not a measured result
from the Severson 2019 dataset. The dataset is the reference for what the
features mean and for the range of the values (150 to 2300 cycles to 80%
SOH, 1.1 Ah LFP/graphite A123 cells, 72 fast-charge policies).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LineAssumptions:
    eol_cycle_low: int = 400
    eol_cycle_high: int = 1200
    resistance_delta_limit: float = 0.15
    charge_time_limit_s: float = 720
    source: str = "plant test-line assumption, not a dataset result"


@dataclass(frozen=True)
class Cell:
    cell_id: str
    eol_cycles: int
    resistance_delta: float   # fractional rise in internal resistance
    charge_time_s: float
    batch: str


@dataclass(frozen=True)
class Verdict:
    cell_id: str
    band: str
    action: str
    reasons: tuple


def triage_cell(cell: Cell, a: LineAssumptions = LineAssumptions()) -> Verdict:
    if cell.eol_cycles <= 0:
        raise ValueError("eol_cycles must be positive")
    if cell.resistance_delta < 0 or cell.charge_time_s <= 0:
        raise ValueError("resistance_delta and charge_time_s must be positive")

    reasons = []
    if cell.eol_cycles < a.eol_cycle_low:
        reasons.append(f"predicted life {cell.eol_cycles} below line floor {a.eol_cycle_low}")
    if cell.resistance_delta > a.resistance_delta_limit:
        reasons.append(f"resistance delta {cell.resistance_delta:.3f} above limit")
    if cell.charge_time_s > a.charge_time_limit_s:
        reasons.append(f"charge time {cell.charge_time_s:.0f}s above limit")

    if cell.eol_cycles < a.eol_cycle_low or len(reasons) >= 2:
        return Verdict(cell.cell_id, "reject", "hold and re-test the cell", tuple(reasons))
    if cell.eol_cycles >= a.eol_cycle_high and not reasons:
        return Verdict(cell.cell_id, "premium", "route to long-life allocation", ("life above line premium floor",))
    if reasons:
        return Verdict(cell.cell_id, "watch", "stage in a shorter-duty allocation", tuple(reasons))
    return Verdict(cell.cell_id, "standard", "release to standard dispatch", ("all checks inside limits",))


def triage_batch(cells, a: LineAssumptions = LineAssumptions()):
    verdicts = [triage_cell(c, a) for c in cells]
    counts = {}
    for v in verdicts:
        counts[v.band] = counts.get(v.band, 0) + 1
    return verdicts, counts
