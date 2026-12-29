"""SCHEM-18 saved copper checks with KiCad 10 pcbnew, after native parity DRC."""
from collections import defaultdict
import csv
from math import dist, pi
from pathlib import Path

import pcbnew as pcb

import copper_checks as cu

key, xy = cu.key, cu.xy
HERE = Path(__file__).resolve().parent
BOARD = cu.BOARD


def check_pads(board, pads, objects):
    with (HERE / 'reference/anchors.csv').open(newline='') as stream:
        anchors = {r['Reference']: (int(r['X_nm']), int(r['Y_nm']), float(r['Degrees']),
                                    int(r['Layer']), r['Footprint'])
                   for r in csv.DictReader(stream)}
    locks = {f.GetReference(): (*f.GetPosition(), f.GetOrientationDegrees(), f.GetLayer(),
                                str(f.GetFPID().GetUniStringLibId()))
             for f in objects if f.IsLocked()}
    assert len(locks) == 11 and locks == anchors
    assert len(objects) == 182 and len(pads) == 469
    nets = defaultdict(set)
    for pin, pad in pads.items():
        nets[pad.GetNetname()].add(pin)
    assert '' not in nets and len(nets) == 110
    c = board.GetConnectivity()
    c.Build(board)
    unused = 0
    for name, group in nets.items():
        peers = c.GetConnectedItems(pads[min(group)])
        if name.startswith('unconnected-'):
            assert len(group) == len(peers) == 1, group
            unused += 1
        else:
            assert len(group) > 1 and group == {key(p) for p in peers if p.Type() == pcb.PCB_PAD_T}, name
    assert unused == 11
    # Each link must disconnect exactly one fault output, including the two U18 limits.
    raw = nets['/Pressure watchdog and ECU switch/RAW_OK']
    sinks = ('U5.1', 'U5.2', 'U5.14', 'U5.13', 'U18.1', 'U18.6')
    assert raw == {'Q4.1', 'R94.1', 'R95.2', 'U14.3', 'R137.1'} | {f'R{i}.2' for i in range(126, 132)}
    for number, sink in enumerate(sinks, 126):
        pin = f'R{number}.1'
        assert nets[pads[pin].GetNetname()] == {pin, sink}, sink
    print('Six separate RAW_OK fault outputs and shared enable node checked')
    # Top view, left to right from the red OPEN lamp. The lid registers to the PCB.
    for index, i in enumerate((31, 27, 28, 29, 30)):
        led = board.FindFootprintByReference(f'D{i}')
        assert xy(led.GetPosition()) == (78.5 + 7 * index, 97.5) and led.GetLayer() == pcb.F_Cu
        k, a = (pads[f'D{i}.{j}'] for j in (1, 2))
        assert all(xy(p.GetSize()) == (.30, .55) for p in (k, a))
        xk, yk = xy(k.GetPosition())
        xa, ya = xy(a.GetPosition())
        assert yk == ya and abs(xk - xa - (-.80 if i == 31 else .80)) < .001
        assert k.GetNetname() == ('Net-(D31-K)' if i == 31 else 'GND')
        assert a.GetNetname() == f'Net-(D{i}-A)'
    assert nets['/MCU and ADC inputs/DEBUG_LED'] == {'U4.25', 'R122.1'}
    assert nets['/Pressure watchdog and ECU switch/OPTO_K'] == {'Q4.3', 'U6.2', 'R123.2', 'R124.1'}
    assert nets['Net-(Q2-G)'] == {'Q2.1', 'R124.2'}
    assert nets['Net-(D31-K)'] == {'Q2.3', 'D31.1'}
    print('LED row, cathode orientation, PB5 and command sense checked')
    for ref, length, pitch, span, cap, supply in (
            ('U16', 1.10, .95, 2.60, 'C42.2', '5'),
            ('U14', .95, .95, 2.25, 'C35.2', '6'), ('U18', 1.10, .95, 2.70, 'C54.2', '5')):
        lands = [pads[f'{ref}.{i}'] for i in range(1, 7)]
        assert all(xy(p.GetSize()) == (length, .6) for p in lands)
        points = [xy(p.GetPosition()) for p in lands]
        for i, j, mm in ((0, 1, pitch), (1, 2, pitch), (3, 4, pitch), (4, 5, pitch),
                         (0, 5, span), (1, 4, span), (2, 3, span)):
            assert abs(dist(points[i], points[j]) - mm) < .001
        assert dist(points[int(supply)-1], xy(pads[cap].GetPosition())) < (2.1 if ref == 'U16' else 1.8)
    for net, expected in (('+5V', 19), ('+3V3', 15), ('+5V_SENSOR', 9)):
        assert len(nets[net]) == expected
    assert {'R16.2', 'U4.3', 'C21.2', 'C24.2', 'U10.2', 'U8.14'} <= nets['+3V3']
    assert {'U4.4', 'C21.1', 'C24.1'} <= nets['GND']
    power = '/12 V input and regulators/'
    assert {'R133.2', 'R137.2'} <= nets['GND']
    sensor = '/Bosch sensor and harness/'
    assert nets[sensor + 'SENSOR_5V_ENABLE'] == {'U3.4', 'R51.1', 'R133.1'}
    assert {'R136.1', 'U3.1', 'R89.1'} <= nets[sensor + 'SENSOR_FEED']
    assert nets['Net-(U3-OUT)'] == {'U3.10', 'R136.2', 'C5.2', 'R37.1'}
    assert nets[power + 'BUCK_3V3'] == {'U16.3', 'L1.2', 'C46.2', 'C47.2', 'C56.2', 'C57.2', 'C6.2', 'R16.1'}
    assert nets['Net-(U1-OUT)'] == {'U1.3', 'C2.2', 'C3.2', 'C55.2', 'R1.1'}
    by_ref = {f.GetReference(): f for f in objects}
    for ref in ('C2', 'C55', 'C6', 'C46', 'C47', 'C56', 'C57', 'C15', 'C24'):
        assert by_ref[ref].GetValue() == '10uF / 10V', ref
        assert str(by_ref[ref].GetFPID().GetUniStringLibId()) == 'GatewaySchematic:C_0805_2012Metric'
        assert ref + '.1' in nets['GND']
    assert nets[power + 'BUCK_SW'] == {'U16.6', 'L1.1', 'C44.1'}
    assert nets[power + 'BUCK_IN'] == {'F2.2', 'C40.2', 'C41.2', 'C42.2', 'R103.2', 'U16.5'}
    assert nets['Net-(U16-CB)'] == {'U16.1', 'C44.2'}
    assert nets['Net-(U16-EN)'] == {'U16.4', 'R103.1', 'R102.2'}

    def spacing(a, b):
        return dist(xy(pads[a].GetPosition()), xy(pads[b].GetPosition()))

    for ref, size, pitch in [('D1', (2.0, 3.6), 6.8), ('F2', (1.0, 1.8), 2.8)]:
        assert all(xy(pads[f'{ref}.{i}'].GetSize()) == size for i in (1, 2)), ref
        assert abs(spacing(ref + '.1', ref + '.2') - pitch) < .001, ref
    assert nets['BAT_FUSED'] == {'J1.1', 'D1.2', 'D2.2'}
    assert {'D1.1', 'J1.2'} <= nets['GND']
    assert {'D2.1', 'U1.1', 'F2.1', 'C49.2'} <= nets['VBAT_PROT']
    assert spacing('U16.6', 'L1.1') < 3.2 and spacing('U16.3', 'C46.2') < 11
    assert spacing('U16.1', 'C44.2') < 1.7 and spacing('U16.6', 'C44.1') < 1.7
    # Local placement checks in mm, not ST-specified distance limits.
    assert spacing('U1.3', 'C2.2') < 2.3 and spacing('U1.3', 'C55.2') < 2.6
    assert spacing('U4.3', 'C21.2') < 1.6 and spacing('U4.3', 'C24.2') < 3.0
    for target, limit in [('U4.4', 1.1), ('C21.1', .85), ('C24.1', 1.1),
                          ('U16.2', 1.31), ('C42.1', 1.2), ('C46.1', 1.5), ('C47.1', 1.5),
                          ('C55.1', 1.4), ('C56.1', 1.5), ('C57.1', 1.2)]:
        assert any(v.Type() == pcb.PCB_VIA_T and v.GetNetname() == 'GND' and
                   dist(xy(v.GetPosition()), xy(pads[target].GetPosition())) <= limit
                   for v in board.GetTracks()), target
    # Confirm the direct local bypass and both feeds into the same filled plane.
    supply = next(z.GetFilledPolysList(pcb.In2_Cu) for z in board.Zones()
                  if z.GetZoneName() == 'Digital 3V3 distribution' and z.GetNetname() == '+3V3')
    assert supply.OutlineCount() == 1
    links = [t for t in board.GetTracks() if t.GetNetname() == '+3V3']
    ends = {xy(pads[pin].GetPosition()) for pin in ('U4.3', 'C21.2')}
    assert any(t.Type() == pcb.PCB_TRACE_T and t.GetLayer() == pcb.F_Cu
               and {xy(t.GetStart()), xy(t.GetEnd())} == ends for t in links)
    for pin, limit in [('U4.3', 1.1), ('C24.2', 1.0)]:
        assert any(t.Type() == pcb.PCB_VIA_T and supply.Contains(t.GetPosition())
                   and dist(xy(t.GetPosition()), xy(pads[pin].GetPosition())) <= limit
                   for t in links), pin
    cu.check_kelvin(c, pads)
    print('11 anchors, 99 connected nets, 11 unused pins, U4/U14/U16/U18 lands and bypass spacing checked')


def check_drills(objects, vias):
    # Conservative outer polygons. All via drills must clear all mask and paste openings.
    for layer in (pcb.F_Mask, pcb.B_Mask, pcb.F_Paste):
        nearest = (float('inf'), '')
        for fp in objects:
            assert not any(g.IsOnLayer(layer) for g in fp.GraphicalItems())
            for p in fp.Pads():
                if not p.IsOnLayer(layer):
                    continue
                if layer == pcb.F_Paste:
                    offset = p.GetSolderPasteMargin(layer)
                    assert offset.x == offset.y
                    margin = offset.x
                else:
                    margin = p.GetSolderMaskExpansion(layer)
                shape = pcb.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(shape, layer, margin, 500, pcb.ERROR_OUTSIDE)
                assert shape.OutlineCount() > 0
                for v in vias:
                    gap = shape.Distance(v.GetPosition()) - v.GetDrillValue()/2
                    nearest = min(nearest, (gap, key(p)))
        print("Closest via drill edge to", pcb.LayerName(layer), nearest[0] / 1e6, 'mm at', nearest[1])
        assert nearest[0] >= 200000 and nearest[1]


def inspect():
    board = pcb.LoadBoard(str(BOARD))
    objects = list(board.GetFootprints())
    pads = {key(p): p for fp in objects for p in fp.Pads() if p.GetNumber()}
    vias = [t for t in board.GetTracks() if t.Type() == pcb.PCB_VIA_T]
    lines = [t for t in board.GetTracks() if t.Type() == pcb.PCB_TRACE_T]
    tracks = defaultdict(list)
    for t in board.GetTracks():
        tracks[t.GetNetname()].append(t)
    fills = {z.GetZoneName(): z.GetFilledPolysList(z.GetLayer()) for z in board.Zones()
             if z.GetZoneName() and not z.GetIsRuleArea()}
    assert len(lines) == 897 and len(vias) == 322 and len(fills) == 40
    assert all(t.GetDrillValue() == 300000 for t in vias)
    check_pads(board, pads, objects)
    check_drills(objects, vias)
    guards = [z for z in board.Zones() if z.GetZoneName() == 'ECU_contact']
    assert len(guards) == 1 and guards[0].GetIsRuleArea() and guards[0].GetDoNotAllowZoneFills()
    assert guards[0].GetDoNotAllowVias() and set(guards[0].GetLayerSet().Seq()) == set(cu.LAYERS)
    for net in cu.CONTACTS:
        assert tracks[net] and all(t.GetLayer() == pcb.F_Cu and t.Type() == pcb.PCB_TRACE_T
                                   for t in tracks[net])
    cu.check_pours(fills, vias)
    cu.check_returns(board, lines, fills, vias)
    cu.check_corridor(fills['Analog 5 V distribution'], .75,
                            [(77.23, 63.14), (80.75, 74.36), (69.79, 78.59), (51.65, 91.925)])
    cu.check_corridor(fills['Digital 3V3 distribution'], .75,
                            [(101.25, 52.35), (104.25, 67.42), (94.08, 73.30), (94.27, 90.02), (88.27, 93.94)])
    for name, tab, count in [('U1 tab and ground pin', 'U1.4', 19)]:
        shape = fills[name]
        nearby = [v for v in vias if v.GetNetname() == 'GND' and shape.Contains(v.GetPosition())]
        area = shape.Area()/1e12 - sum(pi * (v.GetDrillValue()/2e6)**2 for v in nearby)
        assert len(nearby) >= count
        assert all(not pads[tab].HitTest(v.GetPosition(), v.GetWidth(pcb.F_Cu)//2) for v in nearby)
        print(name, round(area, 2), 'mm² after drill deductions,', len(nearby), 'ground vias')
    cu.check_fills(fills, pads, vias, board.GetTracks())
    cu.check_display(pads, tracks)
    cu.check_planes(board, pads, tracks)
    cu.check_style(board)
    cu.check_corners(board)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    inspect()
