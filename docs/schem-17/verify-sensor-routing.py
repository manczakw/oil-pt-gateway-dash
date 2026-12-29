"""Read-only checks on the filled SCHEM-17 sensor block using KiCad 10 pcbnew.

Run alongside verify-power-routing.py and native parity DRC. This verifies
geometry and connectivity, not current limits or pressure warning behavior.
"""

from math import ceil, dist
from pathlib import Path
from runpy import run_path

import pcbnew as pcb


power = run_path(str(Path(__file__).with_name('verify-power-routing.py')))
check, key, xy, point, corridor = (power[k] for k in (
    'check', 'key', 'xy', 'point', 'check_corridor'))

# Exact pad sets for the nets closed by this block, including low-current taps.
GROUPS = (
    'R89.1 U15.4 C4.2 R6.2 R51.2 U3.1',
    'U3.2 R6.1 R15.2', 'U3.3 R15.1 R24.2', 'U3.4 R51.1',
    'U3.7 R34.2', 'R34.1 R85.1', 'U3.8 C28.2', 'U3.9 R23.2 R58.1',
    'U3.10 C5.2 R37.1',
    'R37.2 C8.2 D7.1 J2.3 R110.2 R74.2 R76.2 R26.2 R78.2 R72.1 R46.2',
    'U15.1 R90.2', 'R90.1 R91.2 U5.11', 'R92.1 R93.2 U5.10', 'D20.1 R71.1',
    'U14.1 R74.1 R110.1 R75.2 D23.3', 'U14.5 C38.2', 'U14.6 R42.1',
)
RETURNS = ('U3.5 U3.6 U3.11 C4.1 C5.1 C8.1 C28.1 D7.3 J2.6 R24.1 R85.2 '
           'U15.2 C39.1 U5.12 R91.1 R93.1 U13.2 U13.3 U14.2 R75.1 C38.1 D23.1')


def check_pins(c, pads):
    def peers(pin):
        return {key(item) for item in c.GetConnectedItems(pads[pin])
                if item.Type() == pcb.PCB_PAD_T}

    for pins in GROUPS:
        pin, *rest = pins.split()
        net = pads[pin].GetNetname()
        expected = {pin, *rest}
        members = {k for k, pad in pads.items() if pad.GetNetname() == net}
        check(expected == members == peers(pin), f'Check {net} at {pins}')
    for pin, expected in [('J1.2', RETURNS), ('R1.2', 'R89.2 U15.3 U15.5 C39.2'),
                          ('U13.1', 'R71.2 R92.2')]:
        missing = set(expected.split()) - peers(pin)
        check(not missing, f'Check {pin} to {missing}')
    check(len(c.GetConnectedItems(pads['D7.2'])) == 1, 'Check unused D7.2')
    print(f'{len(GROUPS)} nets complete, {len(RETURNS.split())} returns and local bias checked')


def check_kelvin(c, pads):
    lengths = [power['kelvin_length'](c, pads, pin, shunt)
               for pin, shunt in [('U15.3', 'R89.2'), ('U15.4', 'R89.1')]]
    check(abs(lengths[0] - lengths[1]) < 0.001 and max(lengths) < 2.0, 'Check shunt matching')
    print(f'Kelvin lengths in mm — {lengths[0]:.4f}, {lengths[1]:.4f}')


def check_fills(fills, pads, vias, tracks):
    for name, pins in [
        ('Sensor shunt to eFuse', 'R89.1 C4.2 U3.1'),
        ('U3 protected output to R37', 'U3.10 C5.2 R37.1'),
        ('R37 to sensor connector', 'R37.2 C8.2 D7.1 J2.3'),
        ('U3 RTN and bypass returns', 'U3.5 U3.6 U3.11 R85.2 C4.1 C5.1'),
        ('J2 sensor return', 'J2.6'), ('D7 connector clamp ground', 'D7.3'),
        ('C8 harness bypass ground', 'C8.1'),
    ]:
        shape = fills[name]
        check(shape.OutlineCount() == 1, f'Check islands in {name}')
        for pin in pins.split():
            check(shape.Contains(pads[pin].GetPosition()), f'Lost {pin} in {name}')
        nearby = [v for v in vias if shape.Contains(v.GetPosition())]
        if pads[pins.split()[0]].GetNetname() == 'GND':
            check(len(nearby) >= 3 and all(v.GetNetname() == 'GND' for v in nearby),
                  f'Check ground vias in {name}')
        else:
            check(not nearby, f'Check via in {name}')
    corridor(fills['Sensor shunt to eFuse'], 0.50, [(76.8, 66.15), (73.4, 71.3)])
    corridor(fills['U3 protected output to R37'], 0.50, [(70.60, 71.23), (68.95, 72.26)])
    trunk = fills['R37 to sensor connector']
    corridor(trunk, 0.59, [(67.48, 72.25), (56.25, 73.13)])
    corridor(trunk, 1.00, [(65.54, 70.99), (56.25, 73.13)])
    # Keep the separate pickup clear of the main feed until it reaches J2.
    pickup = [t for t in tracks if t.Type() == pcb.PCB_TRACE_T and
              t.GetNetname() == '+5V_SENSOR' and t.GetLayer() == pcb.F_Cu and
              t.GetWidth() >= 300000]
    for x, y in [(58.47, 72.64), (60.60, 72.16), (65.36, 72.16), (66.70, 73.50)]:
        site = point(x, y)
        check(any(t.HitTest(site) for t in pickup), f'Check sense lead at {x}, {y}')
        check(not trunk.Contains(site), 'Connector sense pickup merged into load pour')
    island = fills['R78 excitation sample']
    check(any(all(island.Contains(point(x, y), i) for x, y in [(86.50, 84.80), (87.95, 88.25)])
              for i in range(island.OutlineCount())), 'Check R78 crossing on In2')
    print('Front load corridors, bypass grounds and connector takeoff checked')


def check_reference(tracks, vias, fills, pads):
    # Check edges as well as centerlines. Ignore only the immediate clearance
    # at a via of the sampled net. Other-net antipads still count as gaps.
    nets = {pads[s.split()[0]].GetNetname() for s in GROUPS} | {'/ANALOG_CLAMP_2V5'}
    sites = {}
    for v in vias:
        sites.setdefault(v.GetNetname(), []).append(
            (xy(v.GetPosition()), v.GetWidth(pcb.F_Cu) / 2e6 + 0.27))
    samples = 0
    for t in tracks:
        net = t.GetNetname()
        if net not in nets or t.Type() != pcb.PCB_TRACE_T:
            continue
        if t.GetLayer() == pcb.B_Cu:
            check(net in ('+5V_SENSOR', '/~{EFUSE_FLT}', '/ANALOG_CLAMP_2V5'),
                  f'Unexpected layer change on {net}')
            # Local comparator and overvoltage bias cross above the digital rail.
            # The separate clamp trunk on the left stays above the analog rail.
            right_branch = (net == '/ANALOG_CLAMP_2V5' and
                            min(t.GetStart().x, t.GetEnd().x) >= 92_000_000)
            plane = 'Digital 3V3 distribution' if right_branch else 'Analog 5 V distribution'
        else:
            check(t.GetLayer() == pcb.F_Cu, f'Check layer of {net}')
            plane = 'System reference'
        a, b = xy(t.GetStart()), xy(t.GetEnd())
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = dist(a, b)
        count = ceil(length / 0.01)
        radius = t.GetWidth() / 2e6
        for i in range(count + 1):
            x, y = a[0] + dx * i / count, a[1] + dy * i / count
            if any(dist((x, y), pos) < gap for pos, gap in sites.get(net, [])):
                continue
            for offset in (-radius, 0, radius):
                site = point(x - offset * dy / length, y + offset * dx / length)
                check(fills[plane].Contains(site), f'Check {plane} under {net} at {xy(site)}')
                samples += 1
    print(f'{samples} reference samples checked')


if __name__ == '__main__':
    board = pcb.LoadBoard(str(power['BOARD']))
    pads = {key(p): p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNumber()}
    connectivity = board.GetConnectivity()
    connectivity.Build(board)
    vias = [v for v in board.GetTracks() if v.Type() == pcb.PCB_VIA_T]
    fills = {z.GetZoneName(): z.GetFilledPolysList(z.GetLayer()) for z in board.Zones()
             if z.GetZoneName() and not z.GetIsRuleArea()}
    check_pins(connectivity, pads)
    check_kelvin(connectivity, pads)
    check_fills(fills, pads, vias, board.GetTracks())
    check_reference(board.GetTracks(), vias, fills, pads)
