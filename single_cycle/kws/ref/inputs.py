"""The test inputs: 490 INT8 values each (49 frames x 10 MFCCs).

Synthetic inputs stress the arithmetic and the layout, and are always there. Real
inputs are INT8 MFCC features of Speech Commands v2 recordings, published by EEMBC for
MLPerf Tiny. EEMBC's files carry no open licence, so they are not in this repository:
fetch_eembc.py downloads them into kws/inputs/.
"""
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
REAL_DIR = ROOT / "kws" / "inputs" / "real"
ALL_DIR = ROOT / "kws" / "inputs" / "eembc_all"

WORDS = ["Down", "Go", "Left", "No", "Off", "On", "Right", "Stop", "Up", "Yes", "Silence", "Unknown"]


def synthetic():
    """{name: 490 int8}. The same bytes on every run."""
    rng = np.random.default_rng(2026)
    ramp = np.array([[(3 * y + 7 * x) % 256 - 128 for x in range(10)] for y in range(49)], dtype=np.int8)
    impulse = np.full((49, 10), 83, dtype=np.int8)     # the zero point everywhere...
    impulse[0, 0] = 127                                # ... except the corners,
    impulse[48, 9] = -128                              # next to the padding
    return {
        "syn_min": np.full(490, -128, dtype=np.int8),
        "syn_max": np.full(490, 127, dtype=np.int8),
        "syn_zp": np.full(490, 83, dtype=np.int8),     # the real value 0.0
        "syn_zero": np.zeros(490, dtype=np.int8),
        "syn_random": rng.integers(-128, 128, 490, dtype=np.int16).astype(np.int8),
        # random too, but with a score that single and double rounding in FC make differ
        "syn_fc_round": np.random.default_rng(8).integers(-128, 128, 490, dtype=np.int16).astype(np.int8),
        "syn_ramp": ramp.ravel(),
        "syn_impulse": impulse.ravel(),
    }


def label_of(path):
    """tst_000005_Down_0.bin -> 0"""
    return int(Path(path).stem.rsplit("_", 1)[1])


def real():
    """{file stem: 490 int8} for the 12 recordings, one per class; empty if not fetched."""
    return {p.stem: np.fromfile(p, dtype=np.int8) for p in sorted(REAL_DIR.glob("*.bin"))}


def regression():
    """Every input gen_kws.py writes expected outputs for."""
    return {**synthetic(), **real()}
