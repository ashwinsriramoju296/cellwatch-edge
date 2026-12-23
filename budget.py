"""Edge inference budget for a battery-cell monitor SoC.

The model answers one question a hardware buyer asks before a pilot:
does this network fit on the part we already ship?

All arithmetic is closed form from the layer list. No benchmark numbers are
invented: any hardware constant is passed in by the caller and printed with
the answer, so a wrong constant is visible in the output.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Layer:
    name: str
    macs: int          # multiply-accumulate operations for one inference
    weights: int       # number of weight values
    act_bytes: int      # bytes of activation traffic for this layer


@dataclass
class Part:
    name: str
    peak_gops: float        # INT8 GOPS at the stated clock, from the datasheet
    sram_bytes: int         # on-chip SRAM
    dram_bps: float         # external memory bandwidth, bytes per second


@dataclass
class Result:
    total_macs: int
    total_gops: float
    weight_bytes: int
    sram_needed_bytes: int
    fits_sram: bool
    compute_ms: float
    memory_ms: float
    bound: str
    notes: List[str] = field(default_factory=list)


def _weight_bytes(weights: int, bits: int) -> int:
    if bits not in (8, 4):
        raise ValueError("bits must be 8 or 4")
    return (weights * bits + 7) // 8


def budget(layers: List[Layer], part: Part, weight_bits: int = 8,
           peak_utilisation: float = 0.35) -> Result:
    """Return the inference budget of one model on one part.

    peak_utilisation is the share of peak GOPS the caller assumes is
    reachable. It is an assumption, not a measurement, and it is printed
    back in the notes.
    """
    if not layers:
        raise ValueError("layers must not be empty")
    if part.peak_gops <= 0 or part.dram_bps <= 0:
        raise ValueError("part constants must be positive")
    if not 0 < peak_utilisation <= 1:
        raise ValueError("peak_utilisation must be in (0, 1]")

    total_macs = sum(l.macs for l in layers)
    total_gops = total_macs * 2 / 1e9
    weight_bytes = _weight_bytes(sum(l.weights for l in layers), weight_bits)
    sram = sum(l.act_bytes for l in layers)
    fits = sram <= part.sram_bytes

    effective_gops = part.peak_gops * peak_utilisation
    compute_s = total_gops / effective_gops if effective_gops else float("inf")
    memory_s = (sram + weight_bytes) / part.dram_bps

    bound = "compute" if compute_s >= memory_s else "memory"
    notes = [
        f"assumed reachable share of peak: {peak_utilisation:.0%}",
        f"weight precision: INT{weight_bits}",
        f"sram headroom: {part.sram_bytes - sram} bytes",
    ]
    if not fits:
        notes.append("model does not fit on-chip; activations spill to DRAM on every layer")
    return Result(
        total_macs=total_macs,
        total_gops=round(total_gops, 6),
        weight_bytes=weight_bytes,
        sram_needed_bytes=sram,
        fits_sram=fits,
        compute_ms=round(compute_s * 1000, 3),
        memory_ms=round(memory_s * 1000, 3),
        bound=bound,
        notes=notes,
    )


def batch_throughput(result: Result, batch: int = 1) -> float:
    """Inferences per second for a batch of independent cells at one edge node."""
    if batch < 1:
        raise ValueError("batch must be at least 1")
    per_inference_ms = max(result.compute_ms, result.memory_ms)
    return round(1000.0 * batch / per_inference_ms, 3)
