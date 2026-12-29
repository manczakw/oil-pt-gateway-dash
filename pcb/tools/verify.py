"""Check SCHEM-18 against Bench J, build variants and DigiKey snapshot.

Run with Python 3 and KiCad CLI 10. Only temporary files are generated.
"""
import csv
from decimal import Decimal
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parents[1]
REFERENCE = HERE / "tools" / "reference"
SCHEMATIC = HERE / 'OIL-LINK.kicad_sch'
CLI = os.environ.get('KICAD_CLI', 'kicad-cli')
QUOTES = HERE / 'order' / 'quotes'
QUOTE = QUOTES / 'digikey-prices-2026-12-28.csv'
CONNECTORS = {'J1', 'J2', 'J3'}
# The LED circuits retain their design MPNs. These are quote candidates only.
ALTERNATES = {
    'XL-1005SYGC': ('APHHS1005CGCK', '754-1101-1-ND'),
    'XL-1005SURC': ('APHHS1005SURCK', '754-1104-1-ND'),
    '0402WGF1002TCE': ('RC0402FR-0710KL', '311-10.0KLRCT-ND'),
    '0402WGF8200TCE': ('RC0402FR-07820RL', '311-820LRCT-ND'),
    'ERA-2AEB2261X': ('TNPW04022K26BEED', '541-4487-1-ND'),
}
# Bench-only links. The two endpoints identify pad 1 and pad 2 respectively.
DEBUG_DNP = {
    'R133': ('U3.4', 'U3.5'),
    'R136': ('U3.1', 'U3.10'),
    'R137': ('Q4.1', 'R95.1'),
}
DNP = {'J4', 'R49', 'R66', 'R111'} | DEBUG_DNP.keys()
SHEETS = {
    'Power': '12 V input and regulators',
    'Sensor': 'Bosch sensor and harness',
    'Watchdog': 'Pressure watchdog and ECU switch',
    'Measurement': 'MCU and ADC inputs',
    'Display': 'SPI OLED display',
}
LEDS = ('D27', 'D28', 'D29', 'D30', 'D31')
DIGITAL_INDICATORS = {'R121', 'R122', 'D29', 'D30'}
# All six active-low fault sources can be isolated independently on the bench.
RAW_LINKS = {
    'R126': 'U5.1', 'R127': 'U5.2', 'R128': 'U5.14', 'R129': 'U5.13',
    'R130': 'U18.1', 'R131': 'U18.6',
}


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def kicad(*args):
    subprocess.run([CLI, 'sch', *args, SCHEMATIC], cwd=HERE, check=True)


def check_pin_map(actual):
    """Apply the same reviewed pin map to schematic XML and native PCB pads."""
    expected = {pin: row['Net'] for row in rows(REFERENCE / 'nets.csv')
                for pin in row['Pins'].split()}
    assert len(expected) == 465 and len(set(expected.values())) == 110
    assert actual == expected, actual.items() ^ expected.items()
    # STM32G031 UFQFPN28 shares VDD/VDDA. R16 must isolate both local capacitors
    # and U4 from the regulated output while leaving U16 feedback connected.
    assert actual['U4.3'] == actual['C21.2'] == actual['C24.2'] == actual['R16.2'] == '+3V3'
    assert actual['U4.4'] == actual['C21.1'] == actual['C24.1'] == 'GND'
    assert actual['R16.1'] == actual['U16.3'] == actual['C46.2'] != actual['R16.2']
    for ref, rail in [('C55', 'U1.3'), ('C56', 'U16.3'), ('C57', 'U16.3')]:
        assert actual[ref + '.1'] == 'GND' and actual[ref + '.2'] == actual[rail], ref
    for ref, (src, dst) in DEBUG_DNP.items():
        assert actual[f'{ref}.1'] == actual[src] != actual[dst] == actual[f'{ref}.2'], ref
    assert actual['R133.2'] == actual['R137.2'] == 'GND'
    assert actual['F2.1'] == actual['D2.1'] == actual['U1.1'] == 'VBAT_PROT'
    assert actual['D1.2'] == actual['J1.1'] == actual['D2.2'] == 'BAT_FUSED'
    assert actual['D1.1'] == actual['J1.2'] == 'GND'
    # F2 feeds VIN, the enable divider and all three local input capacitors directly.
    assert actual['F2.2'] == f"/{SHEETS['Power']}/BUCK_IN" != actual['F2.1']
    assert {pin for pin, net in actual.items() if net == actual['U16.5']} == {
        'F2.2', 'C40.2', 'C41.2', 'C42.2', 'R103.2', 'U16.5'}
    assert actual['R136.1'] == actual['R89.1'] != actual['R89.2']
    assert actual['R136.2'] == actual['R37.1'] != actual['R37.2']


def check_nets(xml):
    actual, pins = {}, {}
    for net in xml.findall('nets/net'):
        for node in net.findall('node'):
            pin = f"{node.get('ref')}.{node.get('pin')}"
            assert pin not in actual, pin
            actual[pin] = net.get('name')
            pins[pin] = node
    check_pin_map(actual)
    for ref, names in [('Q2', 'G S D'),
                       ('U14', '~{RESET} GND ~{MR} CT SENSE VDD'),
                       ('U16', 'CB GND FB EN VIN SW'),
                       ('U18', '~{UV} GND SENSE SET VDD ~{OV}')]:
        for idx, fn in enumerate(names.split(), 1):
            pin = pins[f'{ref}.{idx}']
            assert pin.get('pinfunction') == f'{fn}_{idx}', pin.attrib
    assert pins['U14.4'].get('pintype') == 'passive+no_connect'
    # DS12992, UFQFPN28. GPIO identity matters even if a symbol edit
    # preserves the numbered pin-to-net mapping. See firmware/firmware.md.
    functions = {
        3: 'VDD', 4: 'VSS', 5: 'PF2', 6: 'PA0', 7: 'PA1', 8: 'PA2', 9: 'PA3', 10: 'PA4',
        11: 'PA5', 12: 'PA6', 13: 'PA7', 15: 'PB1', 16: 'PA8', 17: 'PC6',
        20: 'PA13', 21: 'PA14', 24: 'PB4', 25: 'PB5', 27: 'PB7',
    }
    for idx, fn in functions.items():
        pin = pins[f'U4.{idx}']
        assert pin.get('pinfunction') == f'{fn}_{idx}', pin.attrib
    assert pins['U4.25'].get('pintype') == 'bidirectional'
    for ref in LEDS:
        for idx, fn in enumerate(('K', 'A'), 1):
            pin = pins[f'{ref}.{idx}']
            assert pin.get('pinfunction') == f'{fn}_{idx}' and pin.get('pintype') == 'passive', pin.attrib
    for idx, kind in enumerate('passive power_in input input power_in power_out'.split(), 1):
        pin = pins[f'U16.{idx}']
        assert pin.get('pintype') == kind, pin.attrib
    raw = f"/{SHEETS['Watchdog']}/RAW_OK"
    bus = {'Q4.1', 'R94.1', 'R95.2', 'U14.3', 'R137.1'} | {f'{ref}.2' for ref in RAW_LINKS}
    assert {pin for pin, net in actual.items() if net == raw} == bus
    for ref, sink in RAW_LINKS.items():
        branch = {pin for pin, net in actual.items() if net == actual[sink]}
        assert branch == {sink, f'{ref}.1'}, (ref, branch)
        assert pins[sink].get('pintype') == 'open_collector', sink
    assert pins['U14.1'].get('pintype') == 'open_collector'
    print('110 nets and 465 pin assignments match, including six RAW_OK links and three bench straps.')


def check_builds(tmp, xml):
    sheets = xml.findall('design/sheet')
    assert len(sheets) == 6 and sheets[3].get('name') == f"/{SHEETS['Watchdog']}/"
    for sheet in sheets:
        title = sheet.find('title_block')
        assert title.findtext('rev') == 'SCHEM-18'
        assert title.find("comment[@number='1']").get('value').endswith('Bench Rev J')
    parts = {p.get('ref'): p for p in xml.findall('components/comp')}
    paths = {r: part.find('sheetpath').get('names') for r, part in parts.items()}
    assert {r for r, path in paths.items() if path == '/'} == {'FID1', 'FID2', 'FID3'}
    for sheet, refs in [('Power', 'J1 U1 U16 F2 L1 C40 C41 C42 C44 C46 C47 C55 C56 C57 R102 R103 C6 R16 '
                                  'D27 D28 D29 R118 R119 R120 R121'),
                        ('Sensor', 'J2 C8 D6 D7 U3 U13 U15 R133 R136'),
                        ('Watchdog', 'U5 U6 U14 U18 Q3 D5 Q2 D31 R123 R124 R125 R137'),
                        ('Measurement', 'U4 U8 J4 C21 C24 D30 R122'),
                        ('Display', 'J3 U10')]:
        for ref in refs.split():
            assert paths[ref] == f'/{SHEETS[sheet]}/', (ref, paths[ref])
    for ref, part in parts.items():
        if ref.startswith(('R', 'C')):
            assert not part.findtext('value').startswith(('R_', 'C_')), ref
            symbol = part.find('libsource')
            assert symbol.get('lib') == 'Gateway18'
            assert symbol.get('part') in (ref[0], ref[0] + '_Long'), ref
    baseline = {r['Reference']: r for r in rows(REFERENCE / 'parts.csv')}
    assert len(baseline) == 168 and sum(int(v['FALLBACK']) for v in baseline.values()) == 98
    assert parts.keys() == (baseline.keys() | DNP | {'FID1', 'FID2', 'FID3'})
    assert {ref for ref, p in parts.items() if p.find("property[@name='dnp']") is not None} == DNP
    for ref in DEBUG_DNP:
        part = parts[ref]
        assert part.findtext('value') == '0R' and part.findtext('footprint') == baseline['R1']['Footprint'], ref
        for field in ('Manufacturer', 'MPN', 'LCSC'):
            assert (part.findtext(f"fields/field[@name='{field}']") or '') == baseline['R1'][field], ref
    for ref, order_code in [('F2', '283-PTSA120648V016CT-ND'), ('D1', '1801-LSMC24CAHCT-ND')]:
        fields = {a.get('name'): a.text for a in parts[ref].findall('fields/field')}
        assert fields['DigiKey'] == order_code
        assert all(fields[k].startswith('https://') for k in ('Datasheet', 'Manufacturer URL', 'DigiKey URL'))
    assert parts['R111'].findtext('value') == '2.26k'
    assert parts['R111'].findtext("fields/field[@name='MPN']") == 'ERA-2AEB2261X'
    for ref, count in [('F2', 2), ('D1', 2), ('U14', 6), ('U18', 6), ('R111', 2), ('U16', 6), ('D27', 2), ('Q2', 3)]:
        lib, part = parts[ref].findtext('footprint').split(':')
        prefix = HERE / 'libraries'
        footprint = (prefix / (lib + '.pretty') / (part + '.kicad_mod')).read_text()
        pads = footprint.split('(pad "')[1:]
        assert len(pads) == count
        assert all('"F.Cu"' in p and '"F.Paste"' in p for p in pads)
        assert all(any(p.startswith(f'{i}" smd ') for p in pads) for i in range(1, count+1))
    builds = {}
    for variant, total in [('FULL', 168), ('FALLBACK', 98)]:
        output = tmp / 'fit.csv'
        kicad('export', 'bom', '-o', output, '--fields', 'Reference,Value,Manufacturer,MPN,LCSC,Footprint',
              '--ref-range-delimiter', '', '--exclude-dnp', '--variant', variant)
        records = rows(output)
        fit = {r['Reference']: r for r in records}
        assert len(fit) == len(records) == total
        for sheet in (SCHEMATIC, HERE / '01-input-and-regulators.kicad_sch'):
            caption = f'{variant} / {total} PARTS'
            assert caption in ' '.join(sheet.read_text().split()), (sheet, caption)
        assert DNP.isdisjoint(fit), (variant, DNP.intersection(fit))
        assert ('F2' in fit) == ('R16' in fit) == (variant == 'FULL') and 'D1' in fit
        assert fit.keys() == {r for r, v in baseline.items()
                              if variant == 'FULL' or v['FALLBACK'] == '1'}
        for ref, row in fit.items():
            assert row['MPN'] and row['Manufacturer'], row
            assert all(baseline[ref][k] == v for k, v in row.items()), row
            lib, footprint = row['Footprint'].split(':')
            prefix = HERE / 'libraries'
            assert (prefix / (lib+'.pretty') / (footprint+'.kicad_mod')).is_file(), row
        builds[variant] = fit
        if variant == 'FULL':
            assert fit['U16']['Manufacturer'] == 'Texas Instruments'
            for ref in ('C1', 'C42'):
                assert fit[ref] == dict(fit['C49'], Reference=ref)
        print(variant, total, 'fitted parts checked against the reviewed BOM')
    full, fallback = builds['FULL'], builds['FALLBACK']
    assert all(full[k] == v for k, v in fallback.items())
    assert {'J1', 'J2', 'U1', 'U3', 'U13', 'U14', 'U18', 'U5', 'U6', 'U15',
            'Q4', 'Q1', 'R54', 'R3', 'D3', 'C9', 'R72', 'R73', 'C34', 'D21'} <= fallback.keys()
    assert {'C21', 'C24', 'R16', 'U16', 'C42', 'C56', 'C57'} <= full.keys() - fallback.keys()
    assert full['C21']['Value'] == '100nF / 50V'
    assert {'C2', 'C55'} <= fallback.keys() and 'C43' not in parts
    for ref in ('C2', 'C6', 'C15', 'C24', 'C46', 'C47', 'C55', 'C56', 'C57'):
        assert full[ref] == dict(full['C2'], Reference=ref)
        assert full[ref]['Value'] == '10uF / 10V'
        assert full[ref]['Footprint'] == 'GatewaySchematic:C_0805_2012Metric'
    for ref in ('C40', 'C41', 'C51'):
        assert full[ref] == dict(full['C51'], Reference=ref)
        assert full[ref]['Value'] == '4.7uF / 50V'
        assert full[ref]['Footprint'] == 'GatewaySchematic:C_1206_3216Metric'
    assert full['R16'] == dict(full['R1'], Reference='R16')
    assert not {'U4', 'U8', 'U10', 'U16', 'F2', 'J3'} & fallback.keys()
    assert {'D27', 'D28', 'D31', 'R118', 'R119', 'R120', 'R123', 'R124', 'R125', 'Q2'} <= fallback.keys()
    assert DIGITAL_INDICATORS <= full.keys() - fallback.keys()
    for ref in RAW_LINKS:
        assert paths[ref] == f"/{SHEETS['Watchdog']}/", ref
        assert fallback[ref] == dict(fallback['R1'], Reference=ref), ref
    return full, fallback


def check_quote(full):
    """Reconcile every DigiKey line with one direct-wired FULL assembly."""
    quote = rows(QUOTE)
    assert len(quote) == len({p['DigiKey'] for p in quote}) == 62
    assert len({p['Order MPN'] for p in quote}) == len(quote)
    seen, changes = set(), set()
    for line in quote:
        refs = line['Designators'].split(',')
        assert refs and len(refs) == len(set(refs)) and seen.isdisjoint(refs), refs
        seen.update(refs)
        assert {full[r]['MPN'] for r in refs} == set(line['MPN'].split(',')), line
        assert len({full[r]['Footprint'] for r in refs}) == 1, line
        assert len({full[r]['Value'] for r in refs}) == 1, line
        assert line['DigiKey'] and line['Function or value'] and Decimal(line['Net PLN']) > 0
        assert len(refs) <= int(line['Buy']) <= int(line['Stock']), line
        for ref in refs:
            mpn = full[ref]['MPN']
            if mpn != line['Order MPN']:
                assert ALTERNATES.get(mpn) == (line['Order MPN'], line['DigiKey']), line
                changes.add(ref)
    assert changes == set(LEDS) | {f'R{i}' for i in range(118, 124)} | {'R125'}, changes
    assert seen == full.keys() - CONNECTORS and len(seen) == 165
    total = sum(Decimal(p['Net PLN']) for p in quote)
    assert sum(int(p['Buy']) for p in quote) == 199 and total == Decimal('172.96'), total
    print(f'Direct-wire FULL, {len(seen)} fitted, {len(quote)} codes, {total} PLN net parts')
    return quote


def parallel(x, y):
    return x * y / (x + y)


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
    print(f'Nominal primary trip {(max(2*low_a,low_b/ratio_b)/5 - .1) / .08:.3f} bar')
    print('Zero-pressure divider opens vetoed in the DC model. Stuck 2.5 V accepted.')
    # FULL, U8 on, PA0 accidentally driven high, J2.2 open and no
    # other bridge. Ignore switch and GPIO resistance for this DC case.
    checks = parallel(60, 59.7)  # two hardware branches, kohms
    node = parallel(10, 10 + checks)  # R3 in parallel with R54 + checks
    injection = 3.6 * node / (33 + node) * checks / (10 + checks)
    assert injection < min(2*low_a, low_b/ratio_b) and not permit(injection)
    print(f'Open pressure wire with PA0 at 3.6 V through R35: {injection:.3f} V, inhibited')
    # The ADC load is retained on FALLBACK. R111 is DNP unless under test.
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
    with TemporaryDirectory() as work:
        tmp = Path(work)
        kicad('erc', '--exit-code-violations', '-o', tmp/'erc.rpt')
        kicad('export', 'netlist', '--format', 'kicadxml', '-o', tmp/'pins.xml')
        xml = ET.parse(tmp/'pins.xml')
        check_nets(xml)
        full, _ = check_builds(tmp, xml)
        check_quote(full)
    examples()
