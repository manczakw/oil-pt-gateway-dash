"""Compare the routed SCHEM-17 and six-wire SCHEM-18 schematic on the bench.
Run with Python 3 from the placement project. No KiCad or order file is written.
"""
from collections import Counter
import csv
from decimal import Decimal
from itertools import product
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
base = runpy.run_path(str(HERE / 'check.py'))
parallel, span = base['parallel'], base['span']
resistor = base['resistance']  # 0.1%, 25 ppm/K and 100 K unless specified


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


prices = {r['LCSC']: r for r in rows(HERE / 'watchdog-prices.csv')}
parts = {r['Reference']: r for r in rows(ROOT / 'assembly-variants.csv')}
lamps = set('D13 D14 D15 D16 D22 R39 R40 R41 R46 R83 R84 R86 R87 R88 Q2'.split())
# R111 is an optional test load, omitted in both normal builds.
changes = {
    'U14': 'C556462', 'U18': 'C2068033', 'C54': 'C307331',
    'C52': 'C307331', 'C53': 'C307331',
    'R75': 'C728580',  # 1k series sense provision
    'R14': 'C852492',  # keep pull-up above 10k
    'R26': 'C865673', 'R27': 'C860067', 'R33': 'C723585',
    'R76': 'C852492', 'R77': 'C852332', 'R78': 'C860067',
    'R79': 'C728580', 'R110': 'C723585', 'R80': 'C852732', 'R81': 'C852664',
    'D3': 'C7507588', 'D8': 'C7507588', 'D24': 'C7507588', 'D25': 'C7507588',
}


def population(build, option):
    fitted = {k: v['LCSC'] for k, v in parts.items() if v[build] == 'FIT'}
    assert len(fitted) == (176 if build == 'Full' else 96)
    if option != 'live':
        for ref in lamps:
            fitted.pop(ref, None)
    if option == 'single':
        for ref in 'C38 R74 R61 R62 R63 R42'.split():
            del fitted[ref]
        fitted.update(changes)
    else:
        assert option in ('live', 'lamps off')
    return fitted


def basket(build, option):
    fitted = population(build, option)
    order = Counter(fitted.values())
    order.update(C293523=1, C293525=1, C259772=8)
    if build == 'Full':
        order['C841213'] += 1
        order['C385112'] += 7
    return order, len(fitted)


def quote(order):
    result = Decimal(0)
    for code, needed in order.items():
        p = prices[code]
        pack = int(p['Multiple'])
        qty = max(needed + (code == 'C77058'), int(p['Minimum']))  # carry one spare C8
        qty = (qty + pack - 1) // pack * pack
        assert qty <= int(p['Stock']), (code, qty)
        tiers = [tier.split('=') for tier in p['USD by quantity'].split()]
        price = max((int(n), Decimal(usd)) for n, usd in tiers if int(n) <= qty)[1]
        result += price * qty
    return result


def compare():
    for path, pair in [('.', ('Full', 'Full')), ('mixed', ('Full', 'Analog only')),
                       ('analog-only', ('Analog only', 'Analog only'))]:
        src = rows(ROOT / path / 'lcsc-2-2026-12-26.csv')
        for option in ['live', 'lamps off', 'single']:
            (a, na), (b, nb) = [basket(build, option) for build in pair]
            order = a + b
            if option == 'live':
                assert order == Counter({r['LCSC code']: int(r['Fit on two']) for r in src})
            print(f'{path:12} {option:10} fitted {na}+{nb}, {len(order)} codes, USD {quote(order):.4f}')


def secondary(supply=5):
    # U5C B channel. Independent reference and pressure divider. Voltages and ohms.
    for a, b, trim, c, d, offset, i, j in product(
        resistor(10000, 10), resistor(1000, 10), resistor(30000), resistor(34800),
        resistor(24900), (-.0055, .0055), (-130e-9, 130e-9), (-140e-9, 140e-9)
    ):
        bottom = parallel(b, trim)
        threshold = supply * bottom/(a+bottom) + parallel(a, bottom)*i + offset
        yield threshold*(1+c/d) + c*j


def floor(release):
    # NCV308S adjustable threshold and B filter loading. Zero minimum
    # hysteresis assumed when no lower bound is given.
    for a, b, err, hyst, i in product(resistor(34800), resistor(24900), (.972, 1.028),
                                     (0, .0375) if release else (0,), (-140e-9, 140e-9)):
        yield .405 * err * (1+hyst)*(1+a/b) + a*i


def limits():
    # Use the more conservative of +/-0.9% of 5 V or of each threshold.
    # Allow 0.8% of 5 V hysteresis, 1.5 uA through 1k and no other leakage.
    sense = .0015 * 1.002
    uv = 4.8 - .045 - sense
    rise = 4.8 + .045 + .040 + sense
    ov = 5.2 * 1.009 + sense
    print(f'UV min {uv:.6f}, UV release max {rise:.6f}, OV max {ov:.6f} V')
    print(f'Feed plus return drop allowed {(uv-4.75)*1000:.2f} mV, upper reserve {(5.25-ov)*1000:.2f} mV')
    for load in (0, 5):
        live = max(base['dc']['supervisor'](1.157))
        margin = base['margin'](rise, .05, load) - (.50 - .417)
        print(f'+{load} mA at 50 mohm links, live {base["margin"](live,.05,load):+.2f}, '
              f'SCHEM-18 {margin:+.2f} mV')
    # U18 sees J2.3 relative to board ground. Account for both conductors.
    for leg in (.1, .2, .3):
        print(f'{leg:.2f} ohm per leg, Bosch at UV {uv-.0125*2*leg:.6f} V')
    # No-sensor branch, 5 V and no external leakage. mA and kohms.
    idle = 5*sum(1/x for x in [47.06, 94.5, 21.3, 10+parallel(1, 30), 50])
    idle += .343+.080+.0015
    print(f'R89 with sensor disconnected {idle:.3f} mA, pressure tied to excitation {idle+5/parallel(15,59.7):.3f} mA')
    # Sweep the decision separately from the supply permit. A remote
    # 5 V reference is unavailable to the comparator reference dividers.
    reset = span(floor(True))
    for board_v, feed, ret in [(5, 0, 0), (4.8, .0025, .0025), (5, .0025, .0025),
                               (5.20, .0025, .0025), (5, .0025, .010)]:
        a_low = span(base['pressure_edge'](False, True, 80e-9, board_v))
        b_low = span(secondary(board_v))
        lo, hi = [max(xs) for xs in zip(a_low, b_low, reset)]
        remote = board_v - feed - ret
        print(f'At {board_v:g} V, feed/return {feed*1000:g}/{ret*1000:g} mV, '
              f'including sensor example {base["bars"](lo-ret,remote)-.12:.3f}'
              f' to {base["bars"](hi-ret,remote)+.12:.3f} bar')
    print('A low, B low, A high, NCV fall and NCV rise at nominal 5 V')
    for volts in (base['pressure_edge'](False, True, 80e-9), secondary(),
                  base['pressure_edge'](True, True, 80e-9), floor(False), floor(True)):
        lo, hi = span(volts)
        print(f'{lo:.4f} to {hi:.4f} V, {base["bars"](lo):.3f} to {base["bars"](hi):.3f} bar')


def examples():
    # Settled 5 V, powered and current-valid sensor, zero cable/ground error.
    # Exactly one pressure wire. A and B split on the board at J2.2.
    low_a, high_a = 5*10/94.5, 5*10/21.3
    low_b = 5*parallel(1, 30)/(10+parallel(1, 30))
    ratio_b = 24.9/59.7

    def permit(signal, ref_a=low_a, gain_a=.5, ref_b=low_b, gain_b=ratio_b):
        return ref_a < gain_a*signal < high_a and gain_b*signal > max(ref_b, .405*1.0175)

    # Model R26 open, R33 open, R78 open and R81 open separately.
    for zero in (.500, .548):
        for fault in [dict(ref_a=0), dict(gain_a=1), dict(ref_b=0), dict(gain_b=1)]:
            assert not permit(zero, **fault)
    assert not any(permit(v) for v in (0, .5, 5))
    assert all(permit(v) for v in (1.3, 2.5, 4.5))  # includes a stuck midscale fault
    print(f'Nominal primary trip {base["bars"](max(2*low_a,low_b/ratio_b)):.3f} bar')
    print('Zero-pressure divider opens vetoed in the DC model. Stuck 2.5 V accepted.')
    # The ADC load is retained on AnalogOnly. R111 is DNP unless under test.
    normal = parallel(parallel(20, 60), 59.7)  # kohms
    for test, load in [(False, normal), (True, parallel(normal, 2.26))]:
        print(f'R111 {"on fixture" if test else "DNP"}: {load:.3f} kohm, {4.5/load:.3f} mA at 4.5 V')
        for bridge in (22, 2):
            v = 5*load/(load+bridge)
            assert permit(v) == (bridge == 2 or not test)
            print(f'  Open wire and {bridge}k to +5V_SENSOR: {v:.3f} V, permit = {permit(v)}')
        for ntc in (44.864, 5.784):
            branch = parallel(load, ntc)
            v = 2.5*branch/(4.7+branch)
            assert permit(v) != test
            print(f'  Open wire shorted to {ntc}k NTC: {v:.3f} V, permit = {permit(v)}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    base['check_revision']()
    compare()
    limits()
    examples()
