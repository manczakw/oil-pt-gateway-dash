"""Reproduce the SCHEM-17 watchdog proposal screens. No KiCad writes or dependencies.

Run with Python 3. Values are pinned to e889c5f. See SCHEM-17-watchdog.md for
conditions, data sheets and omitted errors. These are DC and RC calculations.
"""
from itertools import product
from math import log


def ends(value, tolerance=0.01):
    return value * (1 - tolerance), value * (1 + tolerance)


def pressure(extra_load=False, series=330, drive=None, ntc=False, bridge=None):
    """Pressure lead open, 5 V excitation. Return J2/3 in volts.

    Conductances in siemens. Collapse R3, R35 and a driven PA0 to Thevenin
    form upstream of R54. Neglect clamp conduction, leakage and mux resistance.
    When the two wires touch, include the R4 pull-up and any driven PA2.
    """
    g, source = 1 / 40000, 0.0  # R32 + R33
    if extra_load:
        g += 2 / 4700
    if bridge:
        g += 1 / bridge
        source += 5 / bridge
    if drive is None:
        g += 1 / 20000  # R54 + R3
    else:
        r_th = 1 / (1 / 10000 + 1 / series)
        g += 1 / (10000 + r_th)
        source += (drive * r_th / series) / (10000 + r_th)
    if ntc:
        g += 1 / 4700
        source += 2.5 / 4700
        if drive is not None:
            g += 1 / (10000 + series)  # R57 + R44
            source += drive / (10000 + series)
    return source / g


def monitor_corners():
    """Trip in mA, with the assumed error budget in the proposal."""
    for shunt, gain, amp_vos, divider, ref, top, bottom, cmp_err in product(
        ends(1), ends(200), (-0.0011, 0.0011), (0.495, 0.505),
        (2.479, 2.521), ends(100000), ends(20000), (-0.0066, 0.0066)
    ):
        threshold = ref * bottom / (top + bottom) + cmp_err
        yield 1000 * (threshold / divider / gain - amp_vos) / shunt


def main():
    low, high = 4/19, 40/43  # J2/3 as a fraction of excitation
    print(f"Nominal J2/3 window at 5 V: {5*low:.3f} to {5*high:.3f} V")
    print("Open pressure lead: J2/3 volts       live    33k    33k+load")
    for case, inputs in [
        ("NTC cross, sensor absent", dict(ntc=True)),
        ("22k to excitation", dict(bridge=22000)),
        ("2k to excitation", dict(bridge=2000)),
        ("PA0 high, U8 on", dict(drive=3.6)),
        ("NTC cross and PA0/2 high", dict(drive=3.6, ntc=True)),
    ]:
        values = [pressure(load, r, **inputs) for load, r in
                  [(False, 330), (False, 33000), (True, 33000)]]
        print(f"{case:33}" + "".join(f"{v:7.3f}" for v in values))
    r_load = 1 / (1/40000 + 1/20000 + 2/4700)
    print(f"Optional load: {r_load:.1f} ohm, {4500/r_load:.3f} mA at 4.5 V")
    print("Resistive bridges still inside window with load (ohms):",
          *(round(r_load * (1/x - 1)) for x in (high, low)))
    tau = (30000 * 10000 / 40000) * 100e-9 * 1000  # ms
    print("Short entry/exit dwell (ms):",
          *(round(tau*log(x), 3) for x in ((1-low)/(1-high), (high-.1)/(low-.1))))
    print("CT charge from zero, low/typ/high (ms):",
          *(round(18*c*v/i + .025, 3) for c, v, i in
            ((.95, 1.17, 1.35), (1, 1.23, 1.15), (1.05, 1.29, .90))))
    trips = list(monitor_corners())
    print(f"Current threshold (mA): {min(trips):.3f} to {max(trips):.3f}")
    # Input ladder, output dividers, LED upper estimate, U3 and INA bias.
    idle_ma = 5 * sum(1/r for r in (44.5, 190, 42.4, 43, 50, 50, 130)) + .343 + .080
    print(f"Indicative unloaded branch: {idle_ma:.3f} mA, "
          f"with 22k bridge: {idle_ma + 5/(22 + 40/3):.3f} mA")


if __name__ == "__main__":
    main()
