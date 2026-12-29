"""Geometry checks shared by the SCHEM-18 inspection steps.

Derived from SCHEM-17's four routing checks, scoped to the current fills,
feedback net and settings. Probe radii are local design checks.
"""
from collections import Counter, defaultdict
from json import loads
from math import atan2, ceil, degrees, dist, hypot, pi, sqrt
from pathlib import Path

import pcbnew as pcb

BOARD = Path(__file__).resolve().parents[1] / 'OIL-LINK.kicad_pcb'
CONTACTS = {'/ECU_SWITCH_SIGNAL', '/ECU_SWITCH_RETURN', 'Net-(Q3-S)', 'Net-(Q3-G)'}
LAYERS = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def key(pad):
    return f'{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}'


def xy(point):
    return point.x / 1e6, point.y / 1e6


def point(x, y):
    return pcb.VECTOR2I(round(x * 1e6), round(y * 1e6))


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
        ('J1 to D1 clamp', 1.50, (56, 60.7), (58.6, 53)),
        ('D1 to J1 surge return', 1.50, (60.6, 60.7), (65.4, 53)),
        ('Clamped supply to D2', 1.50, (61.5, 54.1), (64.1, 58.4)),
        ('Protected supply split', 1.50, (66.1, 62.05), (69.7, 62.15)),
        ('D2 to F2', 1.00, (67.95, 62.12), (80.35, 50.9)),
        ('F2 input', 1.00, (79.95, 50), (79.75, 53.35)),
        ('F2 to VIN vias', 1.00, (79.75, 56.15), (81.15, 58.55)),
        ('F2 to VIN vias', 1.00, (79.75, 56.15), (82.05, 58.55)),
        ('F2 to U16 input bus', 1.00, (81.35, 58.55), (93.38, 57.65)),
        ('U16 VIN and bypass', 1.00, (92.30, 57.6), (97.10, 56.825)),
        ('U16 short switch to L1', 0.80, (90.25, 54.2), (90.25, 56.0)),
        ('L1 output capacitor bank', 1.50, (82.6, 50.2), (90.25, 50.2)),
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


def check_returns(board, tracks, fills, vias):
    prefix = board.FindFootprintByReference('U16').GetSheetname()
    switch, digital = prefix + 'BUCK_SW', prefix + 'BUCK_3V3'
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
        elif net == switch or net.startswith('Net-(U16-'):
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
    check(0 < sense_length < 10, 'Review bottom sense length')
    check(sorted(ends) == [(84.3, 50.225), (86.3, 58.9)], 'Review feedback tap at C46 and U16')
    print(f'{sense_length:.2f} mm bottom sense path, {samples} reference samples checked')


def check_kelvin(c, pads):
    lengths = [kelvin_length(c, pads, pin, shunt)
               for pin, shunt in [('U15.3', 'R89.2'), ('U15.4', 'R89.1')]]
    check(abs(lengths[0] - lengths[1]) < 0.001 and max(lengths) < 2.0, 'Check shunt matching')
    print(f'Kelvin lengths in mm — {lengths[0]:.4f}, {lengths[1]:.4f}')


def check_fills(fills, pads, vias, tracks):
    # Check the dedicated front pours and their ties into the input bus.
    for name, pins, count in [
        ('F2 input', 'C49.2 F2.1', 2),
        ('F2 input bypass return', 'C49.1', 1),
        ('F2 to VIN vias', 'F2.2', 2),
    ]:
        shape = fills[name]
        check(shape.OutlineCount() == 1, f'Check islands in {name}')
        for pin in pins.split():
            check(shape.Contains(pads[pin].GetPosition()), f'Lost {pin} in {name}')
        nearby = [v for v in vias if shape.Contains(v.GetPosition())]
        net = pads[pins.split()[0]].GetNetname()
        check(len(nearby) == count and all(v.GetNetname() == net for v in nearby), name)
        if name == 'F2 to VIN vias':
            check(all(fills['F2 to U16 input bus'].Contains(v.GetPosition()) for v in nearby),
                  'F2 must feed both converter input vias')
    print('Digital PTC input, return and direct feed to both buck input vias checked')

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
    check_corridor(fills['Sensor shunt to eFuse'], 0.50, [(76.8, 66.15), (73.4, 71.3)])
    check_corridor(fills['U3 protected output to R37'], 0.50, [(70.60, 71.23), (68.95, 72.26)])
    trunk = fills['R37 to sensor connector']
    check_corridor(trunk, 0.59, [(67.48, 72.25), (56.25, 73.13)])
    check_corridor(trunk, 1.00, [(65.54, 70.99), (56.25, 73.13)])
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


def check_display(pads, tracks):
    # The protected side of each series resistor must form a single chain
    # through the TVS land with no branch, ending at the connector contact.
    paths = [('R70.2', 'D10.1'), ('R36.2', 'D11.2'), ('R67.2', 'D11.1'),
             ('R69.1', 'D12.2'), ('R68.1', 'D12.1')]
    for index, (source, tvs) in enumerate(paths, 3):
        end = f'J3.{index}'
        net = pads[source].GetNetname()
        ends = Counter()
        for t in tracks[net]:
            check(t.GetLayer() == pcb.F_Cu and t.Type() != pcb.PCB_VIA_T, f'Layer change on {net}')
            ends.update((xy(t.GetStart()), xy(t.GetEnd())))
        start, middle, finish = (xy(pads[k].GetPosition()) for k in (source, tvs, end))
        check(ends[start] == ends[finish] == 1 and ends[middle] == 2
              and all(v == 2 for p, v in ends.items() if p not in (start, finish)),
              f'Check {source} through {tvs} to {end}')
    print('Five continuous front paths through D10–D12 to J3')


def samples(t):
    """Trace center and unit normal every 10 µm or closer, along each segment."""
    steps = ceil(t.GetLength() / 10000)
    x, y = xy(t.GetStart())
    a, b = xy(t.GetEnd())
    dx, dy = a - x, b - y
    length = t.GetLength() / 1e6
    for i in range(steps + 1):
        yield x + dx * i / steps, y + dy * i / steps, -dy / length, dx / length


def check_planes(board, pads, tracks):
    power_sheet = board.FindFootprintByReference('U16').GetSheetname()
    mcu_sheet = board.FindFootprintByReference('U4').GetSheetname()
    check(power_sheet + 'BUCK_SW' in tracks and mcu_sheet + 'SW_PRESS' in tracks,
          'Check power and MCU sheet paths before sampling reference planes')
    # Use the actual union of filled polygons for each reference rail.
    planes = defaultdict(list)
    for z in board.Zones():
        if z.GetZoneName() and not z.GetIsRuleArea():
            planes[z.GetLayer(), z.GetNetname()].append(z.GetFilledPolysList(z.GetLayer()))
    gaps = defaultdict(list)
    for pin, pad in pads.items():
        if pin.startswith('J4.'):
            gaps[pad.GetNetname()].append((xy(pad.GetPosition()), 1.12))
    count = 0
    for net, items in tracks.items():
        # Power-stage copper and the isolated contact have separate checks.
        if net in CONTACTS or net in ('GND', '+3V3', '+5V', 'BAT_FUSED') or net.startswith(
                (power_sheet, 'Net-(U16-')):
            continue
        for t in items:
            if t.Type() == pcb.PCB_VIA_T:
                gaps[net].append((xy(t.GetPosition()), t.GetWidth(pcb.F_Cu) / 2e6 + 0.27))
        for t in items:
            if t.Type() == pcb.PCB_VIA_T:
                continue
            check(t.GetLayer() != pcb.In1_Cu, 'Ground plane cut')
            layer, rail = pcb.In1_Cu, 'GND'
            if t.GetLayer() == pcb.B_Cu:
                layer = pcb.In2_Cu
                rail = '+5V'
                if net == '/ANALOG_CLAMP_2V5':
                    if min(t.GetStart().x, t.GetEnd().x) >= 92_000_000:
                        rail = '+3V3'
                # The long PB5 run is downstream of its series resistor R122.
                elif net in ('/~{DISP_FLT}', 'Net-(D30-A)') or (
                        net.startswith(mcu_sheet) and not net.endswith('_DIV')):
                    rail = '+3V3'
            shapes = planes[layer, rail]
            width = t.GetWidth() / 2e6
            for x, y, nx, ny in samples(t):
                if any(dist((x, y), pos) < gap for pos, gap in gaps[net]):
                    continue
                for d in (-width, 0, width):
                    site = point(x + d * nx, y + d * ny)
                    if not any(poly.Contains(site) for poly in shapes):
                        raise ValueError(f'Check {rail} reference at {xy(site)} on {net}')
                    count += 1
    print(f'{count} reference samples across track edges and centers')


def check_style(board):
    config = loads(BOARD.with_suffix('.kicad_pro').read_text())
    for options in config['board']['design_settings']['teardrop_options']:
        check(not any(options[key] for key in ('td_onpthpad', 'td_onsmdpad',
                                              'td_ontrackend', 'td_onvia')),
              'Review teardrop settings')
    check(not any(z.IsTeardropArea() for z in board.Zones()), 'Found a teardrop fill')
    check(not any(p.GetTeardropsEnabled() for fp in board.GetFootprints() for p in fp.Pads()),
          'Pad teardrops enabled')
    for t in board.GetTracks():
        check(not t.GetTeardropsEnabled(), 'Track or via teardrops enabled')
        if t.Type() == pcb.PCB_VIA_T:
            continue
        check(t.Type() == pcb.PCB_TRACE_T, f'Check curve on {t.GetNetname()}')
        delta = t.GetEnd() - t.GetStart()
        check(delta.x == 0 or delta.y == 0 or abs(delta.x) == abs(delta.y),
              f'Check segment on {t.GetNetname()} at {xy(t.GetStart())}')


def boundaries(board, layer):
    # Union by net so that edges buried inside pads and pours are not counted.
    copper = defaultdict(pcb.SHAPE_POLY_SET)
    pads = [p for fp in board.GetFootprints() for p in fp.Pads()]
    for obj in pads + list(board.GetTracks()):
        if obj.IsOnLayer(layer):
            obj.TransformShapeToPolygon(copper[obj.GetNetname()], layer, 0, 500, pcb.ERROR_INSIDE)
    for zone in board.Zones():
        if zone.GetIsRuleArea() or not zone.IsOnLayer(layer):
            continue
        fill = pcb.SHAPE_POLY_SET(zone.GetFilledPolysList(layer))
        fill.Unfracture()
        copper[zone.GetNetname()].Append(fill)
    for net, shape in copper.items():
        shape.Simplify()
        for i in range(shape.OutlineCount()):
            yield net, shape.COutline(i), 1
            for j in range(shape.HoleCount(i)):
                yield net, shape.CHole(i, j), -1


def arm(points, i, step, radius):
    """Vector to the first intersection of one edge chain with the probe circle."""
    x, y = points[i]
    px = py = 0.0
    for j in range(1, len(points)):
        ax, ay = points[(i + j * step) % len(points)]
        rx, ry = ax - x, ay - y
        if hypot(rx, ry) >= radius:
            dx, dy = rx - px, ry - py
            dot = px * dx + py * dy
            length2 = dx * dx + dy * dy
            discriminant = dot * dot + length2 * (radius**2 - px * px - py * py)
            t = (sqrt(max(0, discriminant)) - dot) / length2
            return px + t * dx, py + t * dy
        px, py = rx, ry
    return None


def notches(chain, side):
    points = [xy(chain.CPoint(i)) for i in range(chain.PointCount())]
    area2 = sum(x * b - a * y for (x, y), (a, b) in zip(points, points[1:] + points[:1]))
    winding = side if area2 > 0 else -side

    def opening(u, v):
        cross = u[1] * v[0] - u[0] * v[1]
        dot = -u[0] * v[0] - u[1] * v[1]
        return 180 + degrees(atan2(winding * cross, dot))

    for i, (x, y) in enumerate(points):
        ax, ay = points[i - 1]
        bx, by = points[(i + 1) % len(points)]
        if opening((ax - x, ay - y), (bx - x, by - y)) >= 89.99:
            continue
        # Reject numerical seams and facets where a round land meets a track.
        for radius in (0.05, 0.10):
            left = arm(points, i, -1, radius)
            right = arm(points, i, 1, radius)
            if left and right and opening(left, right) < 89.95:
                yield (x, y), radius, opening(left, right)
                break


def check_corners(board):
    hits = []
    for layer in LAYERS:
        for net, chain, side in boundaries(board, layer):
            for (x, y), radius, angle in notches(chain, side):
                hits.append(f'{board.GetLayerName(layer)} {net} at ({x:.4f}, {y:.4f}) '
                            f'opens {angle:.1f}° at {radius:.2f} mm')
    check(not hits, '\n'.join(hits))
    print('Four layers checked at 0.05 and 0.10 mm, no acute notches flagged')
