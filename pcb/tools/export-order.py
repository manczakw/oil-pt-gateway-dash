"""Generate SCHEM-18 ordering files from KiCad 10 and the dated supplier snapshot.

Run with KiCad's pcbnew Python, with KICAD_CLI set if needed. No network calls.
Include the two-FULL connector order and separate direct-wire options. No stencil by default.
"""
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import csv
import os
import re
import subprocess
import xml.etree.ElementTree as ET

import pcbnew as pcb
from assembly_map import assembly_map
from verify import (DEBUG_DNP, DNP, QUOTE, QUOTES, SCHEMATIC as SCH, check_builds, check_nets,
                    check_pin_map, check_quote, rows as read)

HERE = Path(__file__).resolve().parents[1]
DOCS = HERE / 'docs'
PCB = SCH.with_suffix('.kicad_pcb')
OUT = HERE / 'order'
CLI = os.environ.get('KICAD_CLI', 'kicad-cli')
KITS = {'FULL-x1': (1, 0), 'FALLBACK-x1': (0, 1), 'Mixed': (1, 1),
        'FULL-x2': (2, 0), 'FALLBACK-x2': (0, 2)}


def cli(*args):
    subprocess.run([CLI, *args], check=True, stdout=subprocess.DEVNULL)


def write(path, header, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def bundle(path, files):
    with ZipFile(path, 'w', compression=ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(files):
            assert f.stat().st_size > 100
            z.write(f, f.name)
    with ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist()) == len(files)
        assert all(z.read(f.name) == f.read_bytes() for f in files)


def check_board(board):
    """Include the empty footprints that the BOM and placement exports omit."""
    # The pulse drop, OIL LINK letters and divider are filled artwork.
    artwork, = [g for g in board.Groups() if g.GetName() == 'OIL LINK']
    shapes = artwork.GetItems()
    assert len(shapes) == 10 and all(
        isinstance(s, pcb.PCB_SHAPE) and s.GetLayer() == pcb.F_SilkS
        and s.GetShape() == pcb.SHAPE_T_POLY and s.IsSolidFill() for s in shapes
    ), 'Check the OIL LINK front artwork'
    legend = Counter(d.GetText() for d in board.GetDrawings()
                     if isinstance(d, pcb.PCB_TEXT) and d.GetLayer() == pcb.F_SilkS
                     and d.GetPosition().x >= pcb.FromMM(104)
                     and pcb.FromMM(85) < d.GetPosition().y < pcb.FromMM(92))
    assert legend == Counter(['rev.1.0.1', '2026-12', 'Manczak']), legend
    row = sorted((d.GetPosition().x, d.GetText()) for d in board.GetDrawings()
                 if isinstance(d, pcb.PCB_TEXT) and d.GetLayer() == pcb.F_SilkS
                 and d.GetPosition().y == pcb.FromMM(96.15))
    labels = ('OPEN', '12V', '5V', '3V3', 'DBG')
    assert row == [(pcb.FromMM(78.5 + 7 * i), label) for i, label in enumerate(labels)], row
    pads = {}
    for f in board.GetFootprints():
        ref = f.GetReference()
        if ref.startswith(('FID', 'H')):
            continue
        assert f.IsDNP() == (ref in DNP), ref
        if ref in DEBUG_DNP or ref == 'R16':
            assert f.GetLayer() == pcb.F_Cu and f.GetValue() == '0R', ref
            assert f.GetFPIDAsString() == 'GatewaySchematic:R_0402_1005Metric', ref
            assert f.GetFieldText('MPN') == 'RC0402JR-070RL', ref
        for pad in f.Pads():
            if pad.GetNumber():
                pin = f'{ref}.{pad.GetNumber()}'
                assert pin not in pads, pin
                pads[pin] = pad.GetNetname().replace('{slash}', '/')
    check_pin_map(pads)


def positions(board, variant, fit, out, labels):
    """Keep the native, connector-equipped placements separate from purchase lists."""
    pos = out / f'{variant}-positions.csv'
    cli('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm',
        '--exclude-dnp', '--variant', variant, '-o', pos, PCB)
    rows = read(pos)
    mounted = {f.GetReference() for f in board.GetFootprints()
               if not f.GetReference().startswith(('FID', 'H')) and not f.GetDNPForVariant(variant)}
    assert mounted == set(fit) == {r['Ref'] for r in rows}
    assert len(rows) == len(fit)
    for r in rows:
        f = board.FindFootprintByReference(r['Ref'])
        x, y = f.GetPosition()
        assert r['Side'] == 'top' and f.GetLayer() == pcb.F_Cu
        assert abs(float(r['PosX']) - x/1e6) < 1e-6 and abs(float(r['PosY']) + y/1e6) < 1e-6
        assert (float(r['Rot']) - f.GetOrientationDegrees()) % 360 == 0
        assert fit[r['Ref']]['Footprint'].split(':')[1] == r['Package']
        assert fit[r['Ref']]['Value'] == r['Val'] == f.GetValue(), r
        if r['Ref'].startswith('C') and f.HasField('Val'):
            assert f.GetFieldText('Val') in ('', r['Val']), r
        for field in ('Manufacturer', 'MPN', 'LCSC'):
            assert f.GetFieldText(field) == fit[r['Ref']][field], (r['Ref'], field)
    groups = defaultdict(list)
    for ref, row in fit.items():
        groups[row['MPN']].append(ref)
    bom = []
    for mpn, refs in groups.items():
        row = fit[refs[0]]
        for ref in refs:
            assert fit[ref] == dict(row, Reference=ref), ref
        bom.append([','.join(refs), len(refs), labels[mpn], row['Value'], row['Manufacturer'],
                    mpn, row['LCSC'], row['Footprint']])
    write(out / f'{variant}-BOM.csv',
          ['Designators','Quantity','Function or value','Value','Manufacturer','MPN','LCSC','Footprint'], bom)


def shopping(full, fallback, quote, out):
    """Keep the one- and two-FULL price breaks distinct from assembly demand."""
    pair_rows = read(QUOTES / 'FULL-x2-Rev-J-estimate-2026-12-28.csv')
    pair = {r['DigiKey Part Number']: r for r in pair_rows}
    assert len(pair) == len(pair_rows) == len(quote) == 62
    assert sum(Decimal(r['Net PLN line']) for r in pair_rows) == Decimal('337.90')
    for name, (nf, na) in KITS.items():
        cart, order = [], []
        for p in quote:
            refs = p['Designators'].split(',')
            first = refs if nf else []
            second = [ref for ref in refs if ref in fallback] if na else []
            need = len(first)*nf + len(second)*na
            if not need:
                continue
            qty, net = need, ''
            if name == 'FULL-x1':
                qty, net = int(p['Buy']), p['Net PLN']
            elif name == 'FULL-x2':
                line = pair[p['DigiKey']]
                qty, net = int(line['Quantity']), line['Net PLN line']
                assert line['Order MPN'] == p['Order MPN'], line
                assert int(line['Fitted']) == need and int(line['Spare']) == qty - need, line
                if 'U16' in refs:
                    assert qty == need + 1, line
                if 'R16' in refs:
                    assert need == 42 and qty == 50, line
            assert need <= qty <= int(p['Stock']), p
            cart.append([p['DigiKey'], qty])
            used = set(first) | set(second)
            changes = [r for r in refs if r in used and full[r]['MPN'] != p['Order MPN']]
            mpns = dict.fromkeys(full[r]['MPN'] for r in refs if r in used)
            order.append([p['Function or value'], p['DigiKey'], p['Order MPN'], need, qty, qty-need,
                          net, p['Stock'], full[refs[0]]['Footprint'],
                          ','.join(first), ','.join(second), ','.join(mpns), ','.join(changes)])
        assert sum(r[3] for r in order) == 165*nf + 96*na
        assert dict(cart).get('283-PTSA120648V016CT-ND', 0) == nf
        assert dict(cart)['1801-LSMC24CAHCT-ND'] == nf + na
        if name == 'FULL-x2':
            assert sum(q for _, q in cart) == 387
        print(name, len(cart), 'codes,', sum(q for _, q in cart), 'pieces')
        write(out / f'{name}-DigiKey-import.csv', ['DigiKey Part Number', 'Quantity'], cart)
        if name == 'FULL-x1':
            imported = read(out / f'{name}-DigiKey-import.csv')
            assert [(r['DigiKey Part Number'], r['Quantity']) for r in imported] == [
                (r['DigiKey'], r['Buy']) for r in quote]
        write(out / f'{name}-shopping.csv',
              ['Function or value','DigiKey','Order MPN','Need','Buy','Spare','Net PLN',
               'Stock 2026-12-28','Footprint','FULL refs','FALLBACK refs','Design MPN',
               'Review alternate at'], order)


def check_plots(board, images):
    """Check file functions, absolute origin and front/back registration in each plot."""
    functions = ('Copper,L1,Top', 'Copper,L2,Inr', 'Copper,L3,Inr', 'Copper,L4,Bot',
                 'Soldermask,Top', 'Soldermask,Bot', 'Legend,Top', 'Legend,Bot', 'Profile,NP')
    layers = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu, pcb.F_Mask, pcb.B_Mask)

    def xy(item):
        point = item.GetPosition()
        return point.x, -point.y

    for index, (path, function) in enumerate(zip(images, functions, strict=True)):
        plot = path.read_text()
        assert f'TF.FileFunction,{function}*' in plot and 'TF.SameCoordinates,Original*' in plot
        assert '%FSLAX46Y46*%' in plot and '%MOMM*%' in plot and plot.strip().endswith('M02*')
        if index < len(layers):
            layer = layers[index]
            expected = Counter(xy(p) for f in board.GetFootprints() for p in f.Pads()
                               if p.IsOnLayer(layer))
            if index < 4:
                expected.update(xy(v) for v in board.GetTracks() if v.Type() == pcb.PCB_VIA_T)
            actual = Counter((int(x), int(y)) for x, y in re.findall(r'^X(-?\d+)Y(-?\d+)D03\*', plot, re.M))
            assert actual == expected, (function, actual-expected, expected-actual)
        elif function == 'Profile,NP':
            profile = re.findall(r'^X(-?\d+)Y(-?\d+)D0(\d)\*', plot, re.M)
            assert [(int(x), int(y), int(op)) for x, y, op in profile] == [
                (48900000, -48500000, 2), (118900000, -48500000, 1),
                (118900000, -100500000, 1), (48900000, -100500000, 1), (48900000, -48500000, 1)]
    print('Nine Gerber layers, 70 × 52 mm outline and copper/mask flash locations verified')


def fabrication(board, tmp, out):
    folder = tmp/'bare'
    cli('pcb','export','gerbers','--no-netlist','--no-x2','--subtract-soldermask',
        '--precision','6','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts',
        '-o',str(folder)+'/',PCB)
    cli('pcb','export','drill','--excellon-separate-th','--drill-origin','absolute',
        '--excellon-units','mm','-o',str(folder)+'/',PCB)
    assert not re.search('^X',next(folder.glob('*-NPTH.drl')).read_text(),re.M)
    drill = next(folder.glob('*-PTH.drl'))
    holes = Counter()
    tools = {}
    for line in drill.read_text().splitlines():
        if line.startswith('T') and 'C' in line:
            tool, diameter = line.split('C')
            tools[tool] = round(float(diameter)*1000)
        elif line.startswith('T'):
            size = tools[line]
        elif line.startswith('X'):
            x, y = line[1:].split('Y')
            holes[round(float(x)*1000), round(-float(y)*1000), size] += 1
    expected = []
    for o in board.GetTracks():
        if o.Type() == pcb.PCB_VIA_T:
            expected.append((o.GetPosition(), o.GetDrillValue()))
    via_count = len(expected)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetDrillSize().x:
                assert p.GetDrillSize().x == p.GetDrillSize().y
                expected.append((p.GetPosition(), p.GetDrillSize().x))
    assert via_count == 322 and len(expected) == holes.total() == via_count + 9
    sizes = Counter(diameter for x, y, diameter in holes.elements())
    assert sizes == {300: via_count, 1100: 5, 2700: 4}, sizes
    for point, dia in expected:
        # KiCad Excellon output rounds the 0.5 micron ties down or up.
        match = next(k for k, n in holes.items() if n and k[2]*1000 == dia and
                     abs(k[0]*1000-point.x) <= 500 and abs(k[1]*1000-point.y) <= 500)
        holes[match] -= 1
    print(len(expected), 'plated drills verified, including', via_count, 'vias')
    images = [next(folder.glob('*.'+ext)) for ext in 'gtl g1 g2 gbl gts gbs gto gbo gm1'.split()]
    check_plots(board, images)
    bundle(out/'JLCPCB-Gerbers.zip', images+[drill])


def stencil(b, name, panels, tmp, out):
    # KiCad's ordinary paste plot includes DNP. Keep the master board intact.
    fp = list(b.GetFootprints())
    edge, = [g for g in b.GetDrawings() if g.IsOnLayer(pcb.Edge_Cuts)]
    expected = Counter()
    for fitted, dy in panels:
        assert DNP.isdisjoint(fitted), (name, DNP.intersection(fitted))
        shift = pcb.VECTOR2I(0, dy*1000000)
        if dy:
            extra = edge.Duplicate()
            extra.Move(shift)
            b.Add(extra)
        for f in fp:
            if f.GetReference() not in fitted:
                continue
            if dy:
                clone = f.Duplicate(False)
                clone.Move(shift)
                b.Add(clone)
            lands = [p for p in f.Pads() if p.IsOnLayer(pcb.F_Paste)]
            assert lands and not any(p.IsOnLayer(pcb.B_Paste) for p in f.Pads())
            for p in lands:
                xy = p.GetPosition() + shift
                expected[xy.x, -xy.y] += 1
    for f in fp:
        if f.GetReference() not in panels[0][0]:
            b.Remove(f)
    path = tmp / f'SCHEM-18-{name}.kicad_pcb'
    pcb.SaveBoard(str(path), b)
    for f in fp:
        if f.GetReference() not in panels[0][0]:
            b.Add(f)
    dest = tmp/name
    cli('pcb','export','gerbers','--no-netlist','--no-x2','--precision','6',
        '--layers','F.Paste,Edge.Cuts','-o',str(dest)+'/',path)
    gtp, gm1 = next(dest.glob('*.gtp')), next(dest.glob('*.gm1'))
    text = gtp.read_text()
    actual = Counter((int(x),int(y)) for x,y in re.findall(r'^X(-?\d+)Y(-?\d+)D03\*',text,re.M))
    assert expected.total() == {"FULL": 458, "FALLBACK": 258, "Mixed": 716}[name]
    assert actual == expected and not re.search(r'^G36|^X.*D01',text,re.M), (actual-expected,expected-actual)
    assert gm1.read_text().count('D01*') == 4*len(panels)
    print(name,actual.total(),'paste flashes verified')
    bundle(out / f'Stencil-{name}.zip', [gtp,gm1])


def offline(path):
    """Flatten relative links and point schematic links at the included PDF pages."""
    text = path.read_text(encoding='utf-8')
    # Keep labels for unbundled code before flattening the remaining links.
    text = re.sub(r'\[([^\]]+)\]\((?:[\w.-]+/)*(?:tools|src)/[^)]*\)', r'\1', text)
    text = re.sub(r'\]\((?:[\w.-]+/)+', '](', text)
    text = text.replace('](03-watchdog-and-ecu-switch.kicad_sch)', '](watchdog.pdf)')
    return re.sub(r'\]\((0[1-5])-[\w-]+\.kicad_sch\)',
                  lambda m: f']({SCH.stem}.pdf#page={int(m[1])+1})', text)


def connector_order(out):
    """Rebuild the signed-in DigiKey list for two FULL boards and one shared OLED."""
    headers = {r['Designators']: r['MPN'] for r in read(out/'FULL-BOM.csv')
               if r['Designators'] in ('J1', 'J2', 'J3')}
    assert headers == {'J1': '43045-0209', 'J2': '43045-0609', 'J3': '505567-0771'}, headers
    base = read(out/'FULL-x2-DigiKey-import.csv')
    extra = read(OUT/'Harness-DigiKey-import.csv')
    cart = [(r['DigiKey Part Number'], int(r['Quantity'])) for r in base + extra]
    assert len(base) == 62 and len(extra) == 10 and len(dict(cart)) == 72
    assert all(q > 0 for _, q in cart) and sum(q for _, q in cart) == 530
    write(out/'FULL-x2-with-harness-DigiKey-import.csv', ['DigiKey Part Number', 'Quantity'], cart)


def handoff(out):
    """Bundle the checked order files and bench references for offline use."""
    def grade_keys(data):
        return {(r['MPN'], r['LCSC'], frozenset(r['Designators'].split(','))) for r in data}

    path = out.parent / 'SCHEM-18-Bench-J.zip'
    grades = read(OUT/'FALLBACK-grades.csv')
    bom = read(out/'FALLBACK-BOM.csv')
    assert len(grades) == len(bom) == 56
    assert grade_keys(grades) == grade_keys(bom), grade_keys(grades) ^ grade_keys(bom)
    connector_order(out)
    with ZipFile(path, 'w', compression=ZIP_DEFLATED, compresslevel=9) as z:
        for doc in ('README.md', 'rev-j.md'):
            z.writestr(doc, offline(OUT/doc))
        z.write(OUT/'FALLBACK-grades.csv', 'FALLBACK-grades.csv')
        z.write(OUT/'Harness-DigiKey-import.csv', 'Harness-DigiKey-import.csv')
        z.write(QUOTE, QUOTE.name)
        for f in sorted(out.iterdir()):
            z.write(f, f.name)
        for doc in (DOCS / 'bench-checks.md', HERE.parent / 'firmware' / 'firmware.md',
                    DOCS / 'buck-layout.md', DOCS / 'wiring.md'):
            z.writestr(doc.name, offline(doc))
        for image in ('buck-copper.png', 'buck-feedback.png'):
            z.write(DOCS / 'images' / image, image)
    with ZipFile(path) as z:
        assert len(z.namelist()) == len(set(z.namelist())) == 31 and z.testzip() is None
        for f in out.iterdir():
            assert z.read(f.name) == f.read_bytes()
        for md in (f for f in z.namelist() if f.endswith('.md')):
            for link in re.findall(r'\]\(([^)]+)\)', z.read(md).decode()):
                if not link.startswith(('https://', 'http://', '#')):
                    assert link.split('#')[0] in z.namelist(), (md, link)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stencils', action='store_true',
                        help='Also plot separate connector-equipped stencils outside the kit.')
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        tmp = Path(work)
        out = tmp/'order'
        out.mkdir()
        cli('sch','erc','--exit-code-violations','-o',tmp/'erc.rpt',SCH)
        for flags in ([], ['--refill-zones']):
            cli('pcb','drc','--all-track-errors','--schematic-parity','--exit-code-violations',
                *flags,'-o',tmp/'drc.rpt',PCB)
        cli('sch','export','netlist','--format','kicadxml','-o',tmp/'pins.xml',SCH)
        xml = ET.parse(tmp/'pins.xml')
        check_nets(xml)
        full, fallback = check_builds(tmp, xml)
        quote = check_quote(full)
        labels = {mpn: r['Function or value'] for r in quote for mpn in r['MPN'].split(',')}
        for ref, role in [('J1', 'Power'), ('J2', 'Sensor and ECU'), ('J3', 'Display')]:
            labels[full[ref]['MPN']] = f'{role} connector (omit for direct wire)'
        b = pcb.LoadBoard(str(PCB))
        check_board(b)
        for variant, fit in [('FULL', full), ('FALLBACK', fallback)]:
            positions(b, variant, fit, out, labels)
            assembly_map(b, variant, fit, labels, out)
        shopping(full, fallback, quote, out)
        fabrication(b, tmp, out)
        if args.stencils:
            stencil(b, 'FULL', [(full,0)], tmp, tmp)
            stencil(b, 'FALLBACK', [(fallback,0)], tmp, tmp)
            stencil(b, 'Mixed', [(full,0),(fallback,76)], tmp, tmp)
        cli('sch', 'export', 'pdf', '-o', out/SCH.with_suffix('.pdf').name, SCH)
        cli('sch', 'export', 'pdf', '--pages', '4', '-o', out/'watchdog.pdf', SCH)
        kit = handoff(out)
        production = HERE/'production'
        production.mkdir(exist_ok=True)
        for path in out.iterdir():
            destination = production if path.suffix in {'.pdf', '.zip'} else OUT
            (destination/path.name).write_bytes(path.read_bytes())
        for archive in tmp.glob('*.zip'):
            (production/archive.name).write_bytes(archive.read_bytes())
        print('Checked offline kit:', production/kit.name)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
