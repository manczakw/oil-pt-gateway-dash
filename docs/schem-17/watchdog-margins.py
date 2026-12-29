"""SCHEM-17 split supply. Reproduce the DC screens in watchdog-margins.md.

Run with Python 3, no dependencies. Constants belong to this schematic revision.
Inputs include explicit engineering assumptions. This is not a safety proof.
"""
from itertools import product


def resistance(ohms, ppm=25, tolerance=.001):
    e = tolerance + 100 * ppm * 1e-6
    return (ohms*(1-e), ohms*(1+e))


def parallel(x, y):
    return x*y/(x+y)


def span(xs):
    a = tuple(xs)
    return min(a), max(a)


def report(name, limits, unit='V'):
    print(f'{name:30} {limits[0]:.6f} .. {limits[1]:.6f} {unit}')


def efuse(uv, low, high):
    # Solve both ladder nodes with independent signed currents.
    for a, b, c, u, v, t in product(
        resistance(34800), resistance(2260), resistance(10000, 10),
        (-1e-7, 1e-7), (-1e-7, 1e-7), (low, high)
    ):
        if uv:
            yield t + a*((t+c*v)/(b+c) + u)
        else:
            yield t + (a+b)*(t/c + v) + a*u


def supervisor(t):
    for a, b, c, v, i in product(
        resistance(4700, 10), resistance(10000, 10), resistance(1000, 10),
        (t*.99, t*1.01), (-180e-9, 180e-9)
    ):
        yield v + parallel(a, b)*(v/c + i)


# -40..125 C gives a worst 100 K change from 25 C. The extended A grade
# has 15 mV total voltage error at 100 uA. Add both load steps to 15 mA.
VREF = 2.5-(.015+.0012+.008), 2.5+(.015+.0012+.008)


def overvoltage():
    for a, b, c, d, v, e, i, j in product(
        resistance(30000), resistance(20000, 10), resistance(1000, 10),
        resistance(4700, 10), VREF, (-.0055, .0055), (-50e-9, 50e-9),
        (-130e-9, 130e-9)
    ):
        x = v*d/(c+d) + i*parallel(c, d) + e
        yield x*(1+a/b) + a*j


def current():
    # mA. The 1.1 mV amplifier and 6.6 mV comparator error allowances
    # are assumptions, including bias, as in docs/SCHEM-17-watchdog.py.
    for shunt, gain, vos, a, b, v, c, d, e in product(
        resistance(1, 25, .001), resistance(200, 20, .01),
        (-.0011, .0011), resistance(10000, 100, .01),
        resistance(10000, 100, .01), VREF, resistance(75000, 100, .01),
        resistance(20000, 10), (-.0066, .0066)
    ):
        threshold = v*d/(c+d) + e
        yield 1000*((threshold*(a+b)/b)/gain - vos)/shunt


def loads():
    # kOhm, mA. Sensor disconnected. Nominal resistive paths, max LED
    # estimate with zero forward drop. Leakage and clamp effects excluded.
    dividers = (47.06, 190, parallel(4.7, 10)+1, 43, 50, 130)
    idle = 5*sum(1/x for x in dividers) + .343 + .080
    for name, load, idle_ma in (
        ('Full or passive loads kept', parallel(40, 20), idle+.100),
        ('All of 04 omitted', 40, idle),
    ):
        print(name)
        print(f'  Quiescent {idle_ma:.3f} mA, NTC cross {2.5*load/(load+4.7):.3f} V')
        for r in (22, 2, 0):
            print(f'  {r}k excitation bridge {5*load/(load+r):.3f} V, '
                  f'{idle_ma+5/(load+r):.3f} mA')


if __name__ == '__main__':
    report('U3 UV start', span(efuse(True, 1.18, 1.23)))
    report('U3 OV trip', span(efuse(False, 1.18, 1.23)))
    report('U3 OV recovery', span(efuse(False, 1.09, 1.135)))
    fall, rise = span(supervisor(1.15)), span(supervisor(1.157))
    report('U14 falls', fall)
    report('U14 rises', rise)
    report('U5C high inhibit', span(overvoltage()))
    report('U5D total branch threshold', span(current()), 'mA')
    remaining = 1000*(4.95-rise[1]) - 16*resistance(1, 25, .001)[1] - 15*.8
    print(f'J2 to Bosch allowance at UV {1000*(fall[0]-4.75):.3f} mV')
    print(f'Loaded startup allowance after U3 and R89 {remaining:.3f} mV')
    v = VREF[1]
    drive = 1000*(4.95-1.25-v)/resistance(820, 100, .01)[1]
    load = sum(1000*v/r for r in (
        resistance(4700, 100, .01)[0],
        resistance(1000, 10)[0] + resistance(4700, 10)[0],
        resistance(75000, 100, .01)[0] + resistance(20000, 10)[0]
    ))
    print(f'U13 available with NTC short, before clamp losses {drive-load:.3f} mA')
    print(f'U3 nominal overload setting {6636/261:.3f} mA')
    rlow, rhigh = resistance(261,100,.01)
    assert rhigh < 267
    print(f'U3 ILIM resistor {rlow:.2f} .. {rhigh:.2f} kOhm')
    print(f'U3 high sensitivity from 267k table {32*267/rlow:.2f} mA')
    # Nominal 100 nF slew capacitor and 1.1 uF output, excluding harness/sensor.
    slew = 1.98e-6 * 24.6 / 100e-9
    print(f'U3 slew {slew/1000:.3f} V/ms, board inrush {slew*1.1e-3:.3f} mA')
    # Keep the 100 K resistor screen and TI's PFM regulation allowance.
    fb = span((1+top/bottom)*error for top, bottom, error in product(
        resistance(100000), resistance(24900), (.985, 1.025)))
    report('Digital buck sensitivity', fb)
    # Ripple at fixed frequency, only a design check in discontinuous operation.
    ripple = span(v*(1-v/vin)/(freq*inductance) for v, vin, freq, inductance in
                  product(fb, (14.4, 16, 18.5), (.85e6, 1.15e6), (8e-6, 12e-6)))
    report('U16 CCM ripple check', ripple, 'A p-p')
    loads()
