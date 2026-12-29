"""Bench J digital branch and indicators. SI units. See README.md for sources.

Assume F2 fitted, negligible copper drop and three bench straps open.
Static thresholds and ideal LC estimates only. No stability, startup,
transient, fault-containment or temperature qualification is implied.
"""
from itertools import product


def resistor(value, tolerance, ppm):
    # Independent initial error and an assumed 100 K change from 25 °C.
    spread = tolerance + 100 * ppm * 1e-6
    return value * (1 - spread), value * (1 + spread)


def threshold(name, limits, top, bottom, leakage):
    # Positive leakage flows into the IC. Extremes need not occur together.
    cases = [v * (1 + a / b) + i * a for v, a, b, i in
             product(limits, top, bottom, (-leakage, leakage))]
    print(f'{name} {min(cases):.3f} to {max(cases):.3f} V')
    return min(cases), max(cases)


def input_screen():
    # F2 is a thermal PTC. No pass element disconnects sustained overvoltage.
    # Eaton PTSA1206 p. 2. The 1.1 ohm cold and 5 ohm post-trip values are at
    # room temperature. The two examples cannot bound hot resistance.
    print('F2 hold 160 mA at room temperature, 60 mA at 85 C. 10 A fault rating.')
    for voltage in (6.6, 12, 14.4):
        power = 3.3 * (.012 + .050 + 2 * (3.3 - 2) / 820)
        current = power / (.80 * voltage)  # Assumed efficiency, at BUCK_IN.
        print(f'{voltage:g} V buck input: {current*1e3:.2f} mA average, '
              f'{5*current:.3f} V drop at 5 ohms, {current**2*5*1e3:.2f} mW')
    # Ideal step into C40/C41/C42 with constant R. This omits wiring L, D2,
    # capacitor bias and source limits. Verify pulse and fault current separately.
    print(f'14.4 V / 1.1 ohm = {14.4/1.1:.1f} A initial screen, '
          f'RC = {1.1*9.5:.2f} us. Need at least {14.4/10:.2f} ohm total for 10 A.')

    # TPS560430 §7.5 specifies 200 nA at EN = 3.3 V. Treat ±200 nA at
    # the crossing as a sensitivity case, not a guaranteed leakage bound.
    r103 = resistor(100e3, .01, 100)
    r102 = resistor(20e3, .001, 25)
    rise = threshold('U16 VIN enable', (1.10, 1.36), r103, r102, 200e-9)
    fall = threshold('U16 VIN disable', (.95, 1.22), r103, r102, 200e-9)
    assert 4 < fall[0] and rise[1] < 12
    return 36.0  # U16 operating ceiling, not a prediction of the surge clamp.


def ripple(vin, vout, inductance, frequency):
    # TPS560430 eq. 8. Ideal triangular forced-PWM current, peak to peak.
    return vout * (1 - vout / vin) / (inductance * frequency)


def indicator_screen():
    # Illustrative operating point. LED forward voltage and PB5 drive
    # at these currents need measuring. R123 draws current with Q4/Q1 on.
    vf = 2.0
    batt = (12 - vf) / (2 * 10e3)
    analog = (5 - vf) / 2260
    main = (3.3 - vf) / 820
    debug = (3.3 - vf) / 820  # PB5 high with U4 supplied directly from +3V3.
    print('LED estimates D27–31 (mA):', *(round(1000 * i, 3) for i in
                                          (batt, analog, main, debug, analog)))
    print(f'Added U1 load: open {2 * analog * 1e3:.2f} mA, '
          f'closed {(analog + 5 / 10000) * 1e3:.2f} mA')
    # If Q2 gate shorts to ground, ignoring optocoupler conduction
    # bounds the voltage across R7 + U6. This is not a CTR guarantee.
    print(f'R7 + U6 voltage in Q2 gate-short example: {5.2 * 10 / 110:.3f} V')
    # R7 + U6 and the new R123 share Q4 + Q1. Use fixed Vf and
    # effective on-resistances for sensitivity only (see
    # docs/reviews/pre-order-review.md). This does not model CTR or the receiver.
    for rail, opto_vf, r7, series, pullup in [
        (5.00, 1.33, 680, 7.4, 10000), (4.95, 1.50, 686.8, 10.4, 9900)
    ]:
        old = (rail - opto_vf) / (r7 + series)
        # Reduce the R123 and gate path to its Thevenin equivalent.
        vth = rail * series / (pullup + series)
        rth = series * pullup / (pullup + series)
        new = (rail - opto_vf - vth) / (r7 + rth)
        print(f'U6 at {rail:.2f} V, example without/with OPEN: '
              f'{old*1e3:.3f}/{new*1e3:.3f} mA, delta {(new-old)*1e6:.2f} µA')
    return main + debug


def output_screen(vin_max, indicator_load):
    # TPS560430X3F §§7.5, 7.7 and 9.2.2.4–5. FB senses C46/C47 directly.
    low, high = 3.25, 3.35
    logic, oled = .012, .050  # Example operating point, not measured peaks.
    nominal = ripple(14.4, 3.3, 10e-6, 1.1e6)
    worst = ripple(vin_max, high, 8e-6, .935e6)  # L1 initial tolerance only
    peak = logic + oled + worst / 2
    print(f'U16 fixed FB {low:.2f} to {high:.2f} V. No output cutoff.')
    print(f'L1 ripple at 14.4 V {nominal*1e3:.1f} mA p-p '
          f'({100*nominal/.6:.1f}% of 600 mA), high corner {worst*1e3:.1f} mA p-p')
    print(f'At 62 mA, high-corner peak {peak*1e3:.1f} mA. '
          f'At no load, high-corner valley {-worst*500:.1f} mA.')
    assert .20 <= nominal / .6 <= .60
    assert peak < .8 and worst / 2 < .3  # HS peak and LS negative limits
    print(f'With both digital indicators on, estimated load '
          f'{(logic + oled + indicator_load)*1e3:.2f} mA, '
          f'high-corner peak {(peak + indicator_load)*1e3:.1f} mA')
    assert peak + indicator_load < .8
    print('L1 ratings 1.8 A RMS, 2.3 A saturation. HS limit 0.8 to 1.4 A.')

    # Eq. 11 uses C6/C46/C47/C56/C57 nominal before R16. Eq. 12 assumes a linear recovery
    # over eight cycles and an illustrative 50 mV excursion for a 50 mA step.
    cap_ripple = nominal / (8 * 1.1e6 * 50e-6)
    c_min = 4 * oled / (.935e6 * .050)
    print(f'Ideal 50 µF capacitive term {cap_ripple*1e3:.2f} mV p-p nominal. '
          f'50 mA step, 50 mV target at 935 kHz needs {c_min*1e6:.2f} µF effective.')


def pressure_screen():
    """Resistor-only sensitivity at 5 V, with ideal comparators and sensor."""
    def span(func, *args):
        points = [func(*p) for p in product(*args)]
        return min(points), max(points)

    def precise(kohm):
        return resistor(kohm, .001, 25)

    def trip(top, bottom, series, shunt):
        return 5 * bottom / (top + bottom) * (1 + series / shunt)

    # Divider R32/R33 is common to the A low and high comparisons.
    a = span(trip, *map(precise, (84.5, 10, 30, 30)))
    high = span(trip, *map(precise, (11.3, 10, 30, 30)))
    b = span(lambda t, r, p, x, y: 5 / (1 + t/r + t/p) * (1 + x/y),
             *map(precise, (10, 1, 30, 34.8, 24.9)))
    bar = [(max(x, y) - .5) / .4 for x, y in zip(a, b)]
    # U13 at 2.5 V, U15 at 200 V/V. R90/R91 divide the shunt signal.
    # R89 is in ohms. The two divider ratios use kΩ throughout.
    current = span(lambda t, r, sh, hi, lo: 12.5 * r * (hi + lo) / ((t + r) * lo * sh),
                   resistor(75, .01, 100), precise(20), resistor(1, .001, 25),
                   resistor(10, .01, 100), resistor(10, .01, 100))
    # Ideal 1.2 V thresholds on U3, excluding threshold error and input currents.
    ladder = list(map(precise, (34.8, 2.26, 10)))
    uv = span(lambda x, y, z: 1.2 * (1 + x/(y+z)), *ladder)
    ov = span(lambda x, y, z: 1.2 * (1 + (x+y)/z), *ladder)
    for name, pair in [('A (V)', a), ('B (V)', b), ('joint low (bar)', bar),
                       ('overrange (V)', high), ('minimum current (mA)', current),
                       ('U3 UV (V)', uv), ('U3 OV (V)', ov)]:
        print(f'Resistors only, {name}: {pair[0]:.4f} to {pair[1]:.4f}')
    assert uv[1] < 5 < ov[0] and max(*a, *b) < high[0]


def display_screen():
    # TPS22950-Q1 section 7.6. Scale the typical 10–90% rise measured
    # at 1 µF. An overload will change this slope. No panel capacitance here.
    charge = (10e-6 + .1e-6) * .8 * 3.3 / 474e-6
    print(f'C15 + C14 at example slope: {charge*1e3:.1f} mA, '
          f'with 50 mA display {(charge+.05)*1e3:.1f} mA vs 100 mA typical limit.')


if __name__ == '__main__':
    pressure_screen()
    display_screen()
    output_screen(input_screen(), indicator_screen())
