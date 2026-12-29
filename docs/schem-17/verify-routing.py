"""Read-only checks on the routed Placement A board with KiCad 10 pcbnew.

Run native DRC with schematic parity and both block-specific checks as well.
Geometry is checked against saved fills. This cannot test noise or fault response.
"""

from collections import Counter, defaultdict
from math import ceil, dist
from pathlib import Path
from runpy import run_path

import pcbnew as pcb


power = run_path(str(Path(__file__).with_name('verify-power-routing.py')))
check, key, xy, point = (power[k] for k in ('check', 'key', 'xy', 'point'))
CONTACTS = {'/ECU_SWITCH_SIGNAL', '/ECU_SWITCH_RETURN', 'Net-(Q3-S)', 'Net-(Q3-G)'}


def check_nets(board, pads, tracks):
    by_net = defaultdict(set)
    for pin, pad in pads.items():
        by_net[pad.GetNetname()].add(pin)
    check('' not in by_net and len(by_net) == 119 and len(pads) == 489, 'Pin map changed')
    connectivity = board.GetConnectivity()
    connectivity.Build(board)
    unused = 0
    for net, group in by_net.items():
        items = connectivity.GetConnectedItems(pads[min(group)])
        if net.startswith('unconnected-'):
            check(len(group) == len(items) == 1, f'Check unused pin {group}')
            unused += 1
        else:
            found = {key(i) for i in items if i.Type() == pcb.PCB_PAD_T}
            check(group == found and len(group) > 1, f'Check {net} at {group ^ found}')
    check(unused == 14, 'Check intentional no-connects')
    print(f'{len(by_net) - unused} connected nets and {unused} unused pins checked')

    rules = [z for z in board.Zones() if z.GetIsRuleArea() and z.GetZoneName() == 'ECU_contact']
    check(len(rules) == 1 and rules[0].GetDoNotAllowZoneFills()
          and rules[0].GetDoNotAllowVias() and set(rules[0].GetLayerSet().Seq())
          == {pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu}, 'ECU rule area changed')
    for net in CONTACTS:
        check(tracks[net] and all(t.GetLayer() == pcb.F_Cu and t.Type() != pcb.PCB_VIA_T
                                  for t in tracks[net]), f'Check contact net {net}')
    check(not any(z.GetNetname() in CONTACTS and z.GetZoneName() for z in board.Zones()),
          'Unexpected contact pour')
    print('Four isolated nets on the front, four-layer contact exclusion present')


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
                (power_sheet, 'Net-(U16-', 'Net-(U17-')):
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
                if net == 'Net-(D22-A)':
                    rail = '+3V3' if t.GetStart().y > 65_000_000 else 'GND'
                elif net == '/ANALOG_CLAMP_2V5':
                    if min(t.GetStart().x, t.GetEnd().x) >= 92_000_000:
                        rail = '+3V3'
                elif net == '/~{DISP_FLT}' or (net.startswith(mcu_sheet)
                                               and not net.endswith('_DIV')):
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


if __name__ == '__main__':
    board = pcb.LoadBoard(str(power['BOARD']))
    pads = {key(p): p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNumber()}
    tracks = defaultdict(list)
    for t in board.GetTracks():
        tracks[t.GetNetname()].append(t)
    check_nets(board, pads, tracks)
    check_display(pads, tracks)
    check_planes(board, pads, tracks)
