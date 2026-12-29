"""Static SCHEM-17 safety screens. No SPICE models, parts changes or vehicle data.

Run python3 safety/check.py from the placement project. The proposed supervisor
and precision dividers are arithmetic alternatives only. Units V, ohm and A
unless explicitly indicated. See README.md for circuit assumptions and sources.
"""
import csv
import math
from decimal import Decimal
from itertools import product
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
dc = runpy.run_path(str(ROOT / 'watchdog-margins.py'))
parallel, resistance, span = (dc[n] for n in ('parallel', 'resistance', 'span'))
VS = 5.0
LOW = VS * 4 / 19
HIGH = VS * 4 / 4.3
LOAD = parallel(30_000 + 10_000, 10_000 + 10_000)
PICKUP = 0.000417  # upper end of previously modeled front drop
RP = 1.0035  # R89 maximum at 100 K drift
RON = .8  # extrapolated at 5 V, 15 mA, R85 = 261 k
VOS = .0055
IB = 50e-9


def check_revision():
    # verify-builds.py checks this pin table against a live KiCad XML export.
    with (ROOT / 'routing-nets.csv').open() as f:
        nets = {r['KiCad XML net']: set(r['Connected pins (unordered)'].split())
                for r in csv.DictReader(f)}
    for net, expected in {
        '/PST_F1_PRESSURE': 'D6.1 J2.2 R32.1 R54.1',
        '/Watchdog/PRESS_CMP': 'C33.2 D8.3 R32.2 R33.1 U5.4 U5.7',
        'Net-(D24-K1/A2)': 'C12.2 D24.3 R26.1 R27.1 U5.6',
        'Net-(D25-K1/A2)': 'D25.3 R76.1 R77.2 U5.5',
        'Net-(D23-K1/A2)': 'D23.3 R110.1 R74.1 R75.2 U14.1',
        'Net-(D3-K1/A2)': 'C9.2 D3.3 R3.2 R35.1 R54.2',
        '/Watchdog/RAW_OK': 'Q4.1 R61.2 R62.2 R63.2 R94.1 R95.2 U14.3 U5.13',
    }.items():
        assert nets[net] == set(expected.split()), net
    assert set('J2.3 R37.2 R26.2 R76.2 R74.2 R110.2'.split()) <= nets['+5V_SENSOR']
    assert set('J2.6 R3.1 R27.2 R33.2 R75.1 R77.1'.split()) <= nets['GND']
    with (ROOT / 'assembly-variants.csv').open() as f:
        parts = {r['Reference']: r for r in csv.DictReader(f)}
    for code, refs in {
        'C6719132': 'U1', 'C2066907': 'U14', 'C2862873': 'U3', 'C273794': 'R85',
        'C22427715': 'U5', 'C861215': 'R89', 'C188337': 'U15', 'C17168': 'R1 R37',
        'C852397': 'R74', 'C852332': 'R110', 'C852354': 'R75', 'C706410': 'R32',
        'C25804': 'R27 R33', 'C860161': 'R26', 'C25779': 'R76', 'C25744': 'R77 R3',
        'C17414': 'R54', 'C2999598': 'R4', 'C7507573': 'D3 D8 D24 D25',
        'C7507588': 'D23 D26', 'C2157745': 'U13', 'C307331': 'C12 C33',
        'C519551': 'C38', 'C194679': 'U6', 'C534606': 'Q3', 'C137948': 'R5',
    }.items():
        for ref in refs.split():
            row = parts[ref]
            assert row['LCSC'] == code and row['Full'] == row['Analog only'] == 'FIT', ref
    assert parts['R66']['Full'] == parts['R66']['Analog only'] == 'DNP'


def proposed_window(ov=False, recovery=False):
    """TPS3703A4330 with 1k top and ((1k+1k) || 51k) bottom.
    Bound sense input by 1.5 uA (specified at 5 V), plus 80 nA clamp allowance.
    This REQUIRES a new clamp architecture. D23 to 2.5 V cannot stay.
    """
    one = resistance(1000, 10)
    for a, b, c, trim, i, err, hyst in product(
        one, one, one, resistance(51000, 100, .01), (-1.58e-6, 1.58e-6),
        (.993, 1.007), (.003, .008) if recovery else (0.,)
    ):
        sense = 3.3 * (1.04 if ov else .96) * err * (1-hyst if ov else 1+hyst)
        yield sense * (1+a/parallel(b+c, trim)) + a*i


def margin(rise, link, extra=0, candidate=False):
    # mA × ohms = mV. Do not mix remote cable loss into the J2 pickup.
    delta = (1.0 if candidate else 0) + extra
    copper = 0.50 if candidate else PICKUP * 1000
    return (1000*(4.95-rise) - (16+delta)*RP - (15+delta)*RON - copper
            - link * (30.7 + 15 + 2*delta))


def low_at_trip(thresholds, pos, ret):
    return thresholds[0][0] - pos - ret


def voltage_check():
    now = [span(dc['supervisor'](t)) for t in (1.15, 1.157)]
    new = [span(proposed_window(ov, recovery))
           for ov in (False, True) for recovery in (False, True)]
    for name, result in zip(('UV fall', 'UV rise', 'OV rise', 'OV fall'), new):
        print(f'  Proposed {name:7} {result[0]:.6f} .. {result[1]:.6f} V')
    print('  Assuming U1 at 4.950 V, before ground, dynamic and aging allowances')
    for candidate, thresholds in enumerate((now, new)):
        low, high = thresholds[0][0], thresholds[1][1]
        print(f'  {"Proposed" if candidate else "Current"} UV remote budget {(low-4.75)*1000:.2f} mV')
        for link in (0, .010, .050):
            m = margin(high, link, candidate=candidate)
            print(f'    {link*1000:.0f} mohm per link, startup {m:+.2f} mV')
        print(f'    Adding 5 mA with 50 mohm links {margin(high,.05,5,candidate):+.2f} mV')
    assert margin(now[1][1], .05) < 0 < margin(new[1][1], .05, candidate=True)
    # Typical time model and sensitivity to pin current, gain and effective C.
    # Recalculate monitor loading after replacing U14, U5 dividers and deleting D16.
    live = 5*sum(1/r for r in (47.06, 190, parallel(4.7,10)+1, 43, 50, 130, 50)) + .343+.080
    proposed = 5*sum(1/r for r in (47.06, 94.5, 1+parallel(2,51), 21.3, 50, 50)) + .343+.080
    print(f'  Nominal idle before/after {live:.3f}/{proposed:.3f} mA')
    print(f'  Proposed unloaded plus pressure short to excitation {proposed+5/15:.3f} mA')
    duplicate = proposed + 5/94.5 + 5/21.3
    print(f'  With duplicate window, unloaded {duplicate:.3f} mA, '
          f'with pressure short to excitation {duplicate+5/12:.3f} mA')
    # One example of a ground offset explaining why the J2 measurement is inadequate.
    pos, ret = .005, .020
    print(f'  Sensor at UV with 5 mV feed and 20 mV return losses: '
          f'{low_at_trip(now,pos,ret):.4f} / {low_at_trip(new,pos,ret):.4f} V')
    print(f'  C28 nominal ramp {1.98e-6*24.6/100e-9/1000:.3f} V/ms')
    print(f'  C28 fast example {2.33e-6*25.2/75e-9/1000:.3f} V/ms at 75 nF')
    print(f'  Current CT 18 nF charge only {18*1.17/1.35:.2f} .. {18*1.29/.90:.2f} ms')
    print(f'  Candidate CT 6.8 nF nominal {3.066*6.8+.5:.2f} ms')


def pressure_edge(upper, proposed=False, leakage=0., supply=VS):
    # Pressure at the Bosch signal pin, assuming zero cable drop and a stiff
    # source. Unknown differential reverse leakage is applied at each midpoint.
    thick = resistance(10000, 100, .01)
    precision = resistance(10000, 10)
    bottom = precision if proposed else thick
    top = resistance(84500) if proposed else resistance(180000, 10)
    if upper:
        top = resistance(11300) if proposed else resistance(33000, 100, .01)
    cmp_bottom = resistance(30000) if proposed else thick
    ref_error = leakage + IB
    cmp_error = leakage + 2*IB  # two comparator inputs on PRESS_CMP
    for a, b, c, d, offset, i, j in product(
        top, bottom, resistance(30000), cmp_bottom, (-VOS, VOS),
        (-ref_error, ref_error), (-cmp_error, cmp_error)
    ):
        target = supply*b/(a+b) + parallel(a, b)*i + offset
        yield target*(1+c/d) + c*j


def bars(v, supply=VS):
    return (v/supply - .1) / .08


def pressure_check():
    print(f'  Nominal accepted signal {LOW:.4f} .. {HIGH:.4f} V')
    for proposal, leak in [(False, 0), (False, 2e-6), (True, 80e-9)]:
        print(f'  {"Proposed" if proposal else "Current"}, clamp sensitivity {leak*1e6:g} uA')
        for high in (False, True):
            lo, hi = span(pressure_edge(high, proposal, leak))
            print(f'    {"Upper" if high else "Lower"} {lo:.4f} .. {hi:.4f} V, '
                  f'{bars(lo):.3f} .. {bars(hi):.3f} bar')
            if not high:
                print(f'    Including +/-0.12 bar sensor example {bars(lo)-.12:.3f} .. '
                      f'{bars(hi)+.12:.3f} bar')
    # Independent excitation and ground-return errors are separate tests.
    for supply in (4.75, 4.95, 5.05, 5.25):
        lo, hi = span(pressure_edge(False, True, 80e-9, supply))
        print(f'  Proposed full sensor example at {supply:.2f} V, '
              f'{bars(lo,supply)-.12:.4f} .. {bars(hi,supply)+.12:.4f} bar')
    print(f'  U5A and U5B input tau {parallel(30000,10000)*100e-9*1000:.3f} ms')
    print(f'  U5A reference tau {parallel(180000,10000)*100e-9*1000:.3f} ms')
    print('  At 0 bar with signal 0.500 V')
    for label, signal, lower in [('Healthy', .5/4, VS/19),
                                 ('R26 open', .5/4, 0), ('R33 open', .5, VS/19)]:
        print(f'    {label}: {signal:.3f} V vs {lower:.3f} .. {VS/4.3:.3f} V, '
              f'window accepted = {lower < signal < VS/4.3}')
    # Allow for signal and ground movement with a ratiometric sensor.
    for pos, gnd in ((.010,0), (0,.010), (.010,.010)):
        print(f'  Nominal trip with supply/return loss {pos:.3f}/{gnd:.3f} V '
              f'{bars(LOW-gnd,VS-pos-gnd):.4f} bar')
    print(f'  Effective load {LOAD:.1f} ohm')
    for pulldown in (None, 2200):
        load = LOAD if pulldown is None else parallel(LOAD, pulldown)
        print(f'    Pulldown {pulldown}, 4.5 V load {4500/load:.3f} mA')
        print(f'    Accepted 5 V bridges {load*(VS/HIGH-1):.0f} .. {load*(VS/LOW-1):.0f} ohm')
        for bridge in (22000, 2000, 0):
            v = VS*load/(load+bridge)
            print(f'    {bridge} ohm bridge, {v:.3f} V, apparent {bars(v):.2f} bar, '
                  f'window accepted = {LOW < v < HIGH}')
        for temp, r in [(-40, 44864), (0, 5784), (20, 2480), (100, 186.6)]:
            v = 2.5*parallel(load,r)/(4700+parallel(load,r))
            print(f'    NTC cross {temp} C, {v:.3f} V, window accepted = {LOW < v < HIGH}')
    # Charging a 100 nF signal cap for a stiff step into the live divider.
    # After an already-valid high reading, how long to fall past low trip?
    print(f'  4.5 to 0.5 V input step, RC to inhibit '
          f'{.75*math.log(4/(LOW-.5)):.3f} ms before device delays')
    print(f'  A 5 V direct short with R33 unchanged produces {VS/4:.3f} V at U5')
    print(f'  D8 sink alone reaching nominal upper edge {(VS/4 - VS/4.3)/7500*1e6:.2f} uA')
    print(f'  D24 sink alone accepting 0 bar {(VS/19-.5/4)/parallel(180000,10000)*1e6:.2f} uA')
    print(f'  Ideal return lift to reach nominal trip at 0 bar {(LOW-.5)/.9:.3f} V')
    # Proposed pressure network still admits an open lead with a resistive bridge.
    new_load = parallel(60000,20000)
    low_new = VS*2*10/94.5
    high_new = VS*2*10/21.3
    assert low_new < VS*new_load/(new_load+22000) < high_new
    print(f'  Proposed 22k bridge {VS*new_load/(new_load+22000):.3f} V, still accepted')
    # Optional second package, separate precision dividers, shared sensor.
    # One bad local decision cannot overrule the other package's low output.
    dual_load = parallel(new_load, 60000)
    bridge_v = VS*dual_load/(dual_load+22000)

    def permits(signal, lower_open=False, bottom_open=False):
        cmp_v = signal if bottom_open else signal/2
        threshold = 0 if lower_open else low_new/2
        return threshold < cmp_v < high_new/2

    for label, kwargs in [('R26 open', {'lower_open': True}), ('R33 open', {'bottom_open': True})]:
        for zero in (.5, .548):
            decision = permits(zero, **kwargs) and permits(zero)
            assert not decision
            print(f'  Dual window, {label}, {zero:.3f} V zero pressure, permit = {decision}')
    assert permits(bridge_v) and permits(2.5)
    print(f'  Dual window load {dual_load:.0f} ohm, 22k bridge {bridge_v:.3f} V '
          f'({bars(bridge_v):.2f} bar), still accepted')
    print(f'  U6 LED low-drive example {(4.95-1.5)/(680*1.02)*1e3:.3f} mA before Q1/Q4 drops')
    for current in (0.5, 1.25, 2, 5):
        print(f'  R5 alone at {current:g} mA drops {current*.68:.3f} V')


def pack_cost():
    """Only packs that change. No released BOM, taxes or fabrication estimate."""
    with (ROOT / 'safety/candidate-packs.csv').open() as f:
        extra = {r['LCSC']: r for r in csv.DictReader(f)}
    added = Decimal(0)
    for code, row in extra.items():
        qty = int(row['Extra buy'])
        total = qty + (10 if code == 'C7507588' else 0)
        assert total % int(row['Multiple']) == 0
        assert int(row['Minimum']) <= total <= int(row['Listed stock'])
        assert total >= int(row['Extra needed for two']) + (4 if code == 'C7507588' else 0)
        added += qty * Decimal(row['Unit USD'])
    print(f'  Additional packs USD {added:.4f}')
    for build in ('.', 'mixed', 'analog-only'):
        with (ROOT/build/'lcsc-2-2026-12-26.csv').open() as f:
            rows = {r['LCSC code']: r for r in csv.DictReader(f)}
        old = {k: Decimal(r['Subtotal USD']) for k, r in rows.items()}
        # U14, CT, indicators, dedicated LED series packs, R27/R33.
        remove = set('C2066907 C519551 C20346084 C511370 C966765 C22984 C25804'.split())
        if build == 'analog-only':
            remove.update(('C860161', 'C25779'))  # no R99 or ADC input resistors
        else:
            remove.add('C26980')  # D15 resistor
        isolated = sum(old[k] for k in ('C3715014','C534606','C137948','C23228','C194679'))
        subtotal = sum(old.values())
        credit = sum(old[k] for k in remove)
        print(f'  {(build if build != "." else "full"):11} USD {subtotal:.4f} - {credit:.4f} + {added:.4f} '
              f'= {subtotal-credit+added:.4f} before unresolved protection and mechanical costs')
        # Additional U5 pair and five 0402 reference resistors at original prices.
        # The remaining duplicate-window components use spare parts in these packs.
        duplicate = Decimal(0)
        for code, count in [('C22427715', 2), ('C852332', 5)]:
            row = rows[code]
            assert count % int(row['Pack multiple']) == 0
            assert int(row['Buy']) + count <= int(row['Listed stock'])
            duplicate += Decimal(row['Unit USD']) * count
        for code, count in [('C706410', 4), ('C723585', 6), ('C307331', 46)]:
            assert int(rows[code]['Buy']) >= count
        for code, count in [('C865673', 4), ('C860067', 4), ('C852492', 4), ('C7507588', 18)]:
            assert int(extra[code]['Extra buy']) + (10 if code == 'C7507588' else 0) >= count
        print(f'    Option with duplicate window +{duplicate:.4f} USD, '
              f'total {subtotal-credit+added+duplicate:.4f} USD')
        if build == '.':
            print(f'    Option for two Full boards without either output stage '
                  f'-{isolated:.4f} USD, total {subtotal-credit+added-isolated:.4f} USD')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    check_revision()
    voltage_check()
    pressure_check()
    pack_cost()
