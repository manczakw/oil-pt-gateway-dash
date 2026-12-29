"""Reproduce the settled FULL pressure study with the firmware's measure()."""
import argparse
import ctypes
import itertools
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
TARGETS = (0, 100, 140, 180, 200, 300, 500, 1000)  # centibar
HARNESS = ((0, 0, 0), (2500, 2500, 40), (14000, 9000, 1200))  # feed, return, signal µV
NOMINAL = (10000, 10000, 0, 0, 0)
RAIL, SIGNAL = -2, -3

# Let the C compiler handle structure layouts, flags and invalid sentinels.
BRIDGE = """
#include "monitor.h"
_Static_assert(LOW_CBAR == 180, "Revisit the threshold analysis");
int read_pressure(int p, int e, int vref, int pg, int eg, int f, int g, int wire) {
    Sample s = {.pressure=p, .excitation=e, .vref=vref, .ntc=1072, .input=1624};
    Calibration c = NOMINAL_CALIBRATION;
    c.pressure_gain = pg;
    c.excitation_gain = eg;
    c.feed_uv = f;
    c.return_uv = g;
    c.pressure_uv = wire;
    Reading r = measure(&s, 0, 1650, &c);
    if (!r.faults) return r.pressure_cbar;
    if (r.pressure_cbar != INVALID_CBAR) return -1;
    if (r.faults == FAULT_EXCITATION) return -2;
    if (r.faults == FAULT_PRESSURE) return -3;
    return -1;
}
"""


def nearest(n, d):
    return (n + d // 2) // d


def cases(target):
    """Forward circuit in µV. Keep fractional voltages until ADC rounding."""
    for a, b, c, d in itertools.product((99, 101), repeat=4):
        r54, r3, r72, r73 = 10 * a, 10 * b, 30 * c, 20 * d
        rp, re = r54 + r3, r72 + r73
        pg, eg = nearest(5000 * rp, r3), nearest(4000 * re, r73)
        for supply, vdda, harness, offset in itertools.product(
                (4800000, 5000000, 5200000), (3150000, 3300000, 3450000),
                HARNESS, (-12, 0, 12)):
            feed, ground, wire = harness
            vs = supply - feed - ground
            # Bosch ratio = (125 + pressure_cbar) / 1250. No endpoint clipping.
            signal = vs * (125 + target + offset) + 1250 * (ground - wire)
            p = nearest(4095 * signal * r3, 1250 * rp * vdda)
            e = nearest(4095 * supply * r73, re * vdda)
            ref = nearest(1650 * 3000000, vdda)
            yield p, e, ref, (pg, eg, *harness), offset


def summary(values):
    valid = [x for x in values if 0 <= x <= 1000]
    rail, signal = values.count(RAIL), values.count(SIGNAL)
    if not valid or len(valid) + rail + signal != len(values):
        raise ValueError("Unexpected fault or reading outside the 0–10 bar span")
    return f"{min(valid)/100:.2f}–{max(valid)/100:.2f} · {rail} / {signal}"


def study(read):
    # A plausible 2.5 V signal, a grounded signal and loss of excitation.
    for p, e, expected in ((1551, 2482, 500), (0, 2482, SIGNAL), (1551, 0, RAIL)):
        if read(p, e, 1500, *NOMINAL) != expected:
            raise ValueError("Reference fixture failed")
    # 4.760 V at J2.3 and 23 mV lost along a harness put the remote rail
    # outside the allowed band. A nominal build cannot see that difference.
    if (read(1551, 2363, 1500, *NOMINAL) != 531 or
            read(1551, 2363, 1500, 10000, 10000, *HARNESS[-1]) != RAIL):
        raise ValueError("Remote supply control failed")
    rows = ["| True bar | Nominal, ideal | Calibrated, ideal | Nominal, stress | Calibrated, stress |",
            "|---:|---:|---:|---:|---:|"]
    for target in TARGETS:
        ideal, stress = ([], []), ([], [])
        for p, e, ref, correction, offset in cases(target):
            for dp, de, dr in itertools.product((-7, 0, 7), repeat=3):
                for i, profile in enumerate((NOMINAL, correction)):
                    x = read(p + dp, e + de, ref + dr, *profile)
                    stress[i].append(x)
                    if dp == de == dr == 0:
                        ideal[i].append(x)
                        if i and offset == 0 and (x < 0 or abs(x - target) > 1):
                            raise ValueError("Ideal calibration control failed")
        if [len(v) for v in (*ideal, *stress)] != [1296, 1296, 34992, 34992]:
            raise ValueError("Sweep size changed")
        cells = [f"{target/100:.2f}", *map(summary, (*ideal, *stress))]
        rows.append("| " + " | ".join(cells) + " |")
        if target == 180:
            above = [sum(x > 180 for x in values) for values in stress]
            if above != [15271, 16608]:
                raise ValueError("Recheck pressure readings above LOW in PRESSURE.md")
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="also check the table in PRESSURE.md")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        lib = Path(work) / "measure.so"
        subprocess.run([os.environ.get("HOSTCC", "cc"), "-std=c11", "-O2", "-fPIC", "-shared",
                        "-Isrc", "src/measure.c", "-x", "c", "-", "-o", str(lib)],
                       input=BRIDGE, text=True, cwd=ROOT, check=True)
        read = ctypes.CDLL(str(lib)).read_pressure
        read.argtypes = [ctypes.c_int] * 8
        table = study(read)
    print(table)
    if args.check and table not in (ROOT / "PRESSURE.md").read_text(encoding="utf-8"):
        raise SystemExit("Pressure results changed. Review PRESSURE.md.")


if __name__ == "__main__":
    main()
