"""Inspect saved SCHEM-17 fills with KiCad 10's pcbnew module. Read only.

Run after a zone refill and native DRC with schematic parity. Geometric checks
are specific to this placement and do not assess current or temperature.
"""

from math import ceil, dist, pi
from pathlib import Path

import pcbnew as pcb


BOARD = Path(__file__).with_name('oil-pressure-gateway-placement.kicad_pcb')
BLOCK = set('J1 D1 D2 C1 C51 U17 C49 C50 R98 R99 R100 R101 U16 C40 C41 C42 '
            'C43 C44 C45 C46 C47 R96 R97 R102 R103 C48 L1 C10'.split())
ENDPOINTS = {'R39.2', 'U1.1', 'U2.1'}
OPEN = {'U16.8', 'U17.4', 'U17.9'}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def key(pad):
    return f'{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}'


def xy(point):
    return point.x / 1e6, point.y / 1e6


def point(x, y):
    return pcb.VECTOR2I(round(x * 1e6), round(y * 1e6))


def check_connectivity(board):
    pads = {key(p): p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNumber()}
    required = {r for r in pads if r.split('.')[0] in BLOCK} | ENDPOINTS
    check(len(required) == 78 and OPEN <= required, 'Power block pin list changed')
    connectivity = board.GetConnectivity()
    connectivity.Build(board)
    for pin in sorted(required):
        pad = pads[pin]
        net = pad.GetNetname()
        items = connectivity.GetConnectedItems(pad)
        if pin in OPEN:
            check(net.startswith('unconnected-') and len(items) == 1, f'Check unused pin {pin}')
            continue
        peers = {key(p) for p in items if p.Type() == pcb.PCB_PAD_T}
        check(net and not net.startswith('unconnected-'), f'Missing net on {pin}')
        if net == 'GND':
            needed = {'J1.2', 'H1.1', 'H2.1', 'H3.1', 'H4.1'}
        elif net == 'VBAT_PROT':
            needed = {'D2.1', 'R18.1'}
        else:
            needed = {r for r, p in pads.items() if p.GetNetname() == net}
        check(needed <= peers, f'{pin} on {net} cannot reach {sorted(needed - peers)}')
    print(f'{len(required - OPEN)} connected pads and {len(OPEN)} unused pins checked')


def check_corridor(shape, width, sites):
    inset = pcb.SHAPE_POLY_SET(shape)
    inset.Unfracture()
    inset.Deflate(round(width * 5e5), pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, 1000)
    check(any(all(inset.Contains(point(*site), i) for site in sites)
              for i in range(inset.OutlineCount())), f'Lost {width} mm corridor at {sites}')


def check_pours(fills, vias):
    for name in ('J1 to D1 clamp', 'D1 to J1 surge return'):
        poly = fills[name]
        check(poly.OutlineCount() == 1, f'Check islands in {name}')
        holes = sum(pi * (v.GetDrillValue() / 2e6)**2 for v in vias if poly.Contains(v.GetPosition()))
        area = poly.Area() / 1e12 - holes
        print(f'{name} after drill deductions — {area:.2f} mm²')
        check(area >= 64, f'{name} fell below the area target')

    # Erode the filled polygon by half the width. Both points must stay in
    # one remaining island. Width checks exclude holes and pad tapers.
    spans = [
        ('J1 to D1 clamp', 1.50, (56, 60.7), (58.7, 53)),
        ('D1 to J1 surge return', 1.50, (60.6, 60.7), (65.3, 53)),
        ('Clamped supply to D2', 1.50, (61.5, 54.1), (64.1, 58.4)),
        ('Protected supply split', 1.50, (66.1, 62.05), (69.7, 62.15)),
        ('D2 to digital eFuse', 1.00, (67.95, 62.12), (80.35, 50.9)),
        ('U16 paired VIN strap', 1.00, (80.3, 56.5), (92.93, 58.23)),
        ('U16 short switch to L1', 0.70, (86.75, 54.2), (86.75, 55.55)),
        ('L1 output capacitor bank', 1.50, (82.6, 50.2), (91, 50.2)),
    ]
    for name, width, start, end in spans:
        check_corridor(fills[name], width, [start, end])
    print(f'{len(spans)} copper corridors checked')


def kelvin_length(c, pads, pin, shunt):
    """Follow the unbranched sense lead from U15 to its R89 land."""
    lead = list(c.GetConnectedTracks(pads[pin]))
    check(len(lead) == 1, f'Check branch at {pin}')
    middle = list(c.GetConnectedTracks(lead[0]))
    check(len(middle) == 1, f'Check first bend at {pin}')
    tap = [t for t in c.GetConnectedTracks(middle[0]) if t != lead[0]]
    check(len(tap) == 1 and tap[0] in c.GetConnectedTracks(pads[shunt]),
          f'Check direct tap at {shunt}')
    path = lead + middle + tap
    check(all(t.Type() == pcb.PCB_TRACE_T and t.GetLayer() == pcb.F_Cu
              and t.GetWidth() == 200000 for t in path), f'Check sense geometry at {pin}')
    for name, t in [(pin, lead[0]), (shunt, tap[0])]:
        check(t.GetStart().y == t.GetEnd().y == pads[name].GetPosition().y,
              f'Check centered horizontal entry at {name}')
    return sum(dist(xy(t.GetStart()), xy(t.GetEnd())) for t in path)


def check_regulators(board, fills, vias):
    """Check both pre-link nets, the two full rails and their local returns."""
    pads = {key(p): p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNumber()}
    connectivity = board.GetConnectivity()

    def reached(pin):
        return {key(item) for item in connectivity.GetConnectedItems(pads[pin])
                if item.Type() == pcb.PCB_PAD_T}

    for pin, ref, expected in [('R1.2', '+5V', 15), ('R16.2', '+3V3', 16)]:
        members = {r for r, pad in pads.items() if pad.GetNetname() == ref}
        check(len(members) == expected and pin in members, f'Review {ref} pad list')
        check(reached(pin) == members, f'Check {ref} distribution at {members ^ reached(pin)}')
    for pin, others in [('U1.3', 'C2.2 C3.2 R1.1'), ('U2.3', 'C6.2 C17.2 R16.1')]:
        check(reached(pin) == {pin, *others.split()}, f'Check local LDO output at {pin}')
    check(kelvin_length(connectivity, pads, 'U15.3', 'R89.2') < 2, 'Check IN+ length')
    returns = set(('U1.2 U1.4 C1.1 C2.1 C3.1 C51.1 U2.2 C10.1 C6.1 C17.1 '
                   'U15.2 C39.1 U5.12 C32.1 U14.2 C35.1 U4.4 C21.1 C24.1 C25.1 '
                   'U8.7 C13.1 U10.3 C7.1').split())
    check(returns <= reached('J1.2'), f'Check ground at {returns - reached("J1.2")}')
    print('5 V and 3.3 V distribution — 31 pads, both isolation links and local returns checked')

    # Merge only the named front fills to catch a capacitor return that
    # appears connected through In1 but has no direct path to its regulator.
    top = pcb.SHAPE_POLY_SET(fills['U1 tab and ground pin'])
    for name in ('U1 input return to pin 2', 'U1 output return to pin 2', 'Input capacitor ground'):
        top.BooleanAdd(fills[name])
    for shape, pins in [
        (top, 'U1.2 U1.4 C1.1 C2.1 C3.1 C51.1'),
        (fills['U2 tab and bypass returns'], 'U2.2 C10.1 C6.1 C17.1'),
        (fills['U1 output to C2 C3 and R1'], 'U1.3 C2.2 C3.2 R1.1'),
        (fills['U2 output to C6 C17 and R16'], 'U2.3 C6.2 C17.2 R16.1'),
    ]:
        check(any(all(shape.Contains(pads[r].GetPosition(), i) for r in pins.split())
                  for i in range(shape.OutlineCount())), f'Check front copper at {pins}')

    # Measure inside the via banks and plane trunks, excluding local pad necks.
    for shape, width, sites in [
        (top, 0.40, [(72, 62.15), (69.75, 66.2), (74.25, 66.2), (72.5, 65.23)]),
        (fills['U1 output to C2 C3 and R1'], 0.75, [(74.30, 62.15), (74.25, 64.30)]),
        (fills['U2 output to C6 C17 and R16'], 0.75, [(108.21, 64.03), (106, 65.475)]),
        (fills['Analog 5 V distribution'], 0.75,
         [(77.23, 63.14), (80.75, 74.36), (72.48, 79.70), (51.65, 91.925)]),
        (fills['Analog 5 V distribution'], 0.30, [(77.23, 63.14), (103.48, 56.65)]),
        (fills['Digital 3V3 distribution'], 0.75,
         [(104.25, 67.42), (97.10, 76.29), (94.27, 90.02), (88.27, 93.94)]),
    ]:
        check_corridor(shape, width, sites)

    for name, tab, minimum in [('U1 tab and ground pin', 'U1.4', 18),
                               ('U2 tab and bypass returns', 'U2.2', 24)]:
        spreader = fills[name]
        nearby = [v for v in vias if v.GetNetname() == 'GND' and spreader.Contains(v.GetPosition())]
        area = spreader.Area() / 1e12 - sum(pi * (v.GetDrillValue() / 2e6)**2 for v in nearby)
        check(len(nearby) >= minimum, f'Check thermal vias around {tab}')
        for v in nearby:
            check(not pads[tab].HitTest(v.GetPosition(), v.GetWidth(pcb.F_Cu) // 2),
                  f'Via touches the solder land at {tab}')
        print(f'{name} — {area:.2f} mm² after drill deductions, {len(nearby)} ground vias')


def check_returns(board, tracks, fills, vias):
    # SCHEM-17 and SCHEM-18 use different hierarchy paths for the same converter.
    prefix = board.FindFootprintByReference('U16').GetSheetname()
    switch, digital = prefix + 'BUCK_SW', prefix + 'DIGITAL_5V'
    check(any(t.GetNetname() == switch for t in tracks), 'Missing switch trace')
    check(not any(v.GetNetname() == switch for v in vias), 'Switch via found')
    ends = [xy(v.GetPosition()) for v in vias if v.GetNetname() == digital]
    check(len(ends) == 2, 'Review the output sense transitions')
    samples = 0
    sense_length = 0
    for t in tracks:
        net = t.GetNetname()
        sense = net == digital and t.GetLayer() == pcb.B_Cu
        if sense:
            plane = fills['Buck ground and sense reference']
        elif net == switch or net.startswith(('Net-(U16-', 'Net-(U17-')):
            check(t.GetLayer() == pcb.F_Cu, f'{net} changed layers')
            plane = fills['System reference']
        else:
            continue
        a, b = xy(t.GetStart()), xy(t.GetEnd())
        length = dist(a, b)
        if sense:
            sense_length += length
        steps = ceil(length / 0.01)
        dx, dy = b[0] - a[0], b[1] - a[1]
        for i in range(steps + 1):
            x, y = a[0] + dx * i / steps, a[1] + dy * i / steps
            if sense and min(dist((x, y), via) for via in ends) < 0.56:
                continue  # Intentional ground clearances at the two signal vias.
            for side in (-1, 0, 1):
                scale = side * t.GetWidth() / (2e6 * length)
                check(plane.Contains(point(x - scale * dy, y + scale * dx)),
                      f'{net} loses reference near {x:.3f}, {y:.3f} mm')
                samples += 1
    check(sense_length > 0, 'Missing bottom sense connection')
    print(f'{sense_length:.2f} mm bottom sense path, {samples} reference samples checked')


if __name__ == '__main__':
    board = pcb.LoadBoard(str(BOARD))
    check_connectivity(board)
    fills = {z.GetZoneName(): z.GetFilledPolysList(z.GetLayer()) for z in board.Zones()
             if z.GetZoneName() and not z.GetIsRuleArea()}
    vias = [v for v in board.GetTracks() if v.Type() == pcb.PCB_VIA_T]
    check_pours(fills, vias)
    check_regulators(board, fills, vias)
    check_returns(board, [t for t in board.GetTracks() if t.Type() == pcb.PCB_TRACE_T], fills, vias)
