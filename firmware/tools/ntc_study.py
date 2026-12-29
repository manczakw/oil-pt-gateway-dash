"""Reproduce the Rev J PST-F 1 divider comparison. See NTC.md for assumptions."""
import argparse
import csv
import math
import sys
from pathlib import Path


# Bosch 54249355, p. 2, characteristic 2. Temperatures in °C, R in ohms.
OHMS = (44864, 25524, 15067, 9195, 5784, 3740, 2480, 1683, 1167, 824,
        594, 434.9, 323.4, 244, 186.6, 144.5, 113.3, 89.9, 71.9, 58.1)
KNOTS = range(-40, 151, 10)
TEMPS = sorted((*KNOTS, 115))
PULLUPS = (1000, 2200, 3300, 4600, 4700, 10000)
BIAS, LSB = 2.5, 3.3 / 4095
LIFT, LEAD = .009, .6  # Same synthetic harness as test_calibration.c.
K = 273.15
BETA = [math.log(a / b) / (1 / (t + K) - 1 / (t + 10 + K))
        for t, a, b in zip(KNOTS, OHMS, OHMS[1:])]


def curve(t):
    """Local beta interpolation, hotter interval at interior knots."""
    if not -40 <= t <= 150:
        raise ValueError("Temperature outside the Bosch table")
    i = min(int((t + 40) // 10), len(BETA) - 1)
    r = OHMS[i] * math.exp(BETA[i] * (1 / (t + K) - 1 / (KNOTS[i] + K)))
    return r, BETA[i]


def voltage(r, pull, bias=BIAS, lift=0, lead=0):
    return lift + (bias - lift) * (r + lead) / (pull + r + lead)


def code(v):
    return math.floor(v / LSB + .5)


def decode(v, pull, lift=0, lead=0):
    """Strict continuous inverse. No endpoint code allowance or extrapolation."""
    if not lift < v < BIAS:
        return None
    r = pull * (v - lift) / (BIAS - v) - lead
    for i, beta in enumerate(BETA):
        if OHMS[i] >= r >= OHMS[i + 1]:
            return 1 / (1 / (KNOTS[i] + K) + math.log(r / OHMS[i]) / beta) - K
    return None


def point(t, pull):
    r, beta = curve(t)
    v = voltage(r, pull)
    count = code(v)
    slope = BIAS * pull * beta * r / ((pull + r) * (t + K))**2
    harness = voltage(r, pull, lift=LIFT, lead=LEAD)
    amps = BIAS / (pull + r)
    return dict(celsius=t, pull_ohm=pull, ntc_ohm=r, node_mv=1000*v, adc=count,
                deg_per_code=LSB/slope, decoded_c=decode(count*LSB, pull),
                harness_c=decode(code(harness)*LSB, pull),
                corrected_c=decode(code(harness)*LSB, pull, LIFT, LEAD),
                ntc_mw=1000*r*amps**2, pull_mw=1000*pull*amps**2,
                tau_ms=.00047*(10000 + pull*r/(pull + r)))


def margin_ua(pull, r):
    """Low feed, high reference. Reserve U13 minimum before clamp leakage."""
    ref = 2.547
    feed = (4.95 - 1.25 - ref) / (820 * 1.01)
    divider = ref / (75000 * .99 + 20000 * .999)
    return 1e6 * (feed - divider - ref / (pull * .99 + r)) - 68


def cross_24v(pull):
    """Static screening sum in mA, zero diode drops. No other fault inputs."""
    ref = 2.453
    feed = (5.05 - ref) / (820 * .99)
    return 1000 * (feed + (24 - ref) * (1 / pull + 1 / 10000) / .99)


def format_c(t):
    return "OUT" if t is None else f"{t:.2f}"


def tables():
    rows = ["| °C | NTC Ω | IN2 mV | Code | °C/code | Decoded °C | Harness °C | Corrected °C |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for t in TEMPS:
        p = point(t, 4700)
        rows.append(f"| {t} | {p['ntc_ohm']:.2f} | {p['node_mv']:.2f} | {p['adc']} | "
                    f"{p['deg_per_code']:.3f} | {format_c(p['decoded_c'])} | "
                    f"{format_c(p['harness_c'])} | {format_c(p['corrected_c'])} |")
    yield "\n".join(rows)

    r, _ = curve(115)
    rows = ["| R4 Ω | Code | °C/code | Decoded °C | Corners °C | +9 mV °C | +0.6 Ω °C | NTC mW | R4 mW |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for pull in PULLUPS:
        p = point(115, pull)
        corners = [decode(code(voltage(r, pull*a, BIAS*b))*LSB, pull)
                   for a in (.99, 1.01) for b in (.995, 1.005)]
        lifted = decode(code(voltage(r, pull, lift=LIFT))*LSB, pull)
        wire = decode(code(voltage(r, pull, lead=LEAD))*LSB, pull)
        rows.append(f"| {pull} | {p['adc']} | {p['deg_per_code']:.3f} | {p['decoded_c']:.2f} | "
                    f"{min(corners):.2f}–{max(corners):.2f} | {lifted:.2f} | {wire:.2f} | "
                    f"{p['ntc_mw']:.3f} | {p['pull_mw']:.3f} |")
    yield "\n".join(rows)

    rows = ["| R4 Ω | Peak NTC mW | Cold source kΩ | 150 °C margin µA | Short margin µA | 24 V sum mA | R4 at 24 V mW |",
            "|---:|---:|---:|---:|---:|---:|---:|"]
    for pull in PULLUPS:
        source = 43000 + pull * OHMS[0] / (pull + OHMS[0])
        rows.append(f"| {pull} | {1000*BIAS**2/(4*pull):.3f} | {source/1000:.2f} | "
                    f"{margin_ua(pull, OHMS[-1]):.0f} | {margin_ua(pull, 0):.0f} | "
                    f"{cross_24v(pull):.2f} | {1000*(24-2.453)**2/(pull*.99):.1f} |")
    yield "\n".join(rows)


def check(results):
    if len(OHMS) != len(KNOTS) or decode(0, 4700) is not None or decode(BIAS, 4700) is not None:
        raise ValueError("Unexpected NTC table or open/short handling")
    for t, r in zip(KNOTS, OHMS):
        if not math.isclose(curve(t)[0], r):
            raise ValueError(f"Incorrect Bosch point at {t} °C")
    if [point(t, 4700)["adc"] for t in (-40, 20, 115, 150)] != [2808, 1072, 82, 38]:
        raise ValueError("Unexpected nominal ADC codes")
    for pull in PULLUPS:
        cold = voltage(OHMS[0], pull)
        hot = voltage(OHMS[-1], pull)
        last = 4095
        for i in range(-400, 1501):
            p = point(i/10, pull)
            t = p["decoded_c"]
            quantized = p["adc"] * LSB
            if not 0 < p["adc"] <= last or abs(p["node_mv"]/1000 - quantized) > LSB / 2:
                raise ValueError(f"Unexpected ADC transfer at {p}")
            if (t is not None) != (hot <= quantized <= cold):
                raise ValueError(f"Unexpected endpoint handling at {p}")
            if t is not None and not math.isclose(voltage(curve(t)[0], pull), quantized):
                raise ValueError(f"Unexpected decoded value at {p}")
            last = p["adc"]
    doc = (Path(__file__).resolve().parents[1] / "NTC.md").read_text(encoding="utf-8")
    if any(table not in doc for table in results):
        raise SystemExit("NTC results changed. Review NTC.md.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="all temperature and R4 pairs, blank if outside curve")
    parser.add_argument("--check", action="store_true", help="check the model and NTC.md tables")
    args = parser.parse_args()
    results = list(tables())
    if args.check:
        check(results)
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=point(115, 4700), lineterminator="\n")
        writer.writeheader()
        writer.writerows(point(t, pull) for pull in PULLUPS for t in TEMPS)
    else:
        print("\n\n".join(results))


if __name__ == "__main__":
    main()
