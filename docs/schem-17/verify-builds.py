"""Cross-check SCHEM-17 assembly choices, pin lists and purchasing quantities.

Run with Python 3.10+ and KiCad 10. Set KICAD_CLI to the executable if needed.
All native exports are temporary. Pricing checks use the saved CSV snapshots.
"""

import csv
import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = 'oil-pressure-gateway-placement'
CLI = os.environ.get('KICAD_CLI', 'kicad-cli')


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def index(path, key):
    records = rows(path)
    result = {r[key]: r for r in records}
    assert '' not in result and len(result) == len(records), path
    return result


def export(kind, fmt, output, *options):
    source = ROOT / f'{PROJECT}.kicad_{kind}'
    subprocess.run([CLI, kind, 'export', fmt, *options, '-o', str(output), str(source)],
                   cwd=ROOT, check=True)


def check_nets(tmp, analog):
    export('sch', 'netlist', tmp/'nets.xml', '--format', 'kicadxml')
    xml = ET.parse(tmp/'nets.xml')
    nets = {n.get('name'): {p.get('ref')+'.'+p.get('pin') for p in n.findall('node')}
            for n in xml.findall('nets/net')}
    plan = index(ROOT/'routing-nets.csv', 'KiCad XML net')
    assert nets == {k: set(r['Connected pins (unordered)'].split()) for k, r in plan.items()}
    assert nets['/Power/DIGITAL_5V'] == set('L1.2 R96.1 C48.1 C46.2 C47.2 C10.2 U2.1'.split())
    assert nets['/Power/BUCK_SW'] == set('U16.3 U16.12 C44.1 L1.1'.split())
    assert nets['Net-(U16-EN)'] == {'U16.9', 'R102.2', 'R103.1'}
    assert nets['Net-(U17-UVLO)'] == {'U17.2', 'R98.1'}
    assert {'U1.4', 'U13.3', 'U17.11'} <= nets['GND']
    assert {'U5.3', 'U14.4', 'U15.5', 'R89.2'} <= nets['+5V']
    assert {'J2.3', 'R110.2', 'R74.2', 'R37.2'} <= nets['+5V_SENSOR']
    # Keep the PCB's ECU_contact rule selectors limited to the four isolated nets.
    contact = {name: pins for name, pins in nets.items()
               if name.startswith('/ECU_SWITCH_') or name.startswith('Net-(Q3-')}
    assert contact == {
        '/ECU_SWITCH_RETURN': {'J2.1', 'D5.2', 'U6.3'},
        '/ECU_SWITCH_SIGNAL': {'J2.4', 'D5.1', 'Q3.3', 'R66.2'},
        'Net-(Q3-G)': {'U6.4', 'Q3.1', 'R5.1', 'R66.1'},
        'Net-(Q3-S)': {'Q3.2', 'R5.2'},
    }, contact

    def fitted(net):
        return {p.split('.')[0] for p in nets[net]} & analog
    for name in ('+3V3', 'DISPLAY_3V3', '/Power/DIGITAL_5V', '/Power/BUCK_IN', '/Power/BUCK_SW'):
        assert not fitted(name), name
    for name in ('/Watchdog/RAW_OK', '/Watchdog/WATCHDOG_GATE', '/PST_F1_PRESSURE',
                 '+5V', '+5V_SENSOR', '/ECU_SWITCH_RETURN', '/ECU_SWITCH_SIGNAL'):
        assert {p.split('.')[0] for p in nets[name]} - analog <= {'R66'}, name
    print(len(nets), 'net names,', sum(map(len, nets.values())), 'pin assignments checked')


def check_build(tmp, matrix, column, directory, variant=None):
    options = ['--variant', variant] if variant else []
    export('sch', 'bom', tmp/'bom.csv', '--exclude-dnp', '--fields',
           'Reference,Value,Manufacturer,MPN,LCSC,Footprint', '--ref-range-delimiter', '', *options)
    export('pcb', 'pos', tmp/'pos.csv', '--exclude-dnp', '--format', 'csv', '--units', 'mm', *options)
    expected = {r for r in matrix if matrix[r][column] == 'FIT'}
    bom = index(tmp/'bom.csv', 'Reference')
    pos = index(tmp/'pos.csv', 'Ref')
    assert expected == bom.keys() == pos.keys(), column
    for ref, row in bom.items():
        assert all(matrix[ref][key] == v for key, v in row.items()), ref
        assert pos[ref]['Val'] == row['Value'] and pos[ref]['Side'] == 'top', ref
    single = index(directory/'bom.csv', 'LCSC')
    double = index(directory/'bom-2.csv', 'LCSC')
    priced = index(directory/'lcsc-2-2026-12-26.csv', 'LCSC code')
    order = index(directory/'lcsc-import-2-2026-12-26.csv', 'LCSC Part Number')
    assert single.keys() == double.keys() == {k for k in priced if priced[k]['Footprint']}
    assert priced.keys() == order.keys()
    covered = []
    for sku, row in single.items():
        refs = row['References'].split(',')
        covered.extend(refs)
        for ref in refs:
            for field in ('Value', 'Manufacturer', 'MPN', 'LCSC', 'Footprint'):
                assert bom[ref][field] == row[field] == double[sku][field], (field, ref)
        assert sorted(refs) == sorted(double[sku]['References'].split(',')) == sorted(priced[sku]['References'].split(','))
        assert len(refs) == int(row['Quantity']) == int(double[sku]['Quantity per board'])
        assert len(refs)*2 == int(double[sku]['Quantity for two']) == int(priced[sku]['Fit on two'])
        assert row['MPN'] == priced[sku]['Manufacturer part number']
    assert sorted(covered) == sorted(expected)
    total = Decimal(0)
    for sku, row in priced.items():
        buy = int(row['Buy'])
        assert buy == int(order[sku]['Quantity']) and buy % int(row['Pack multiple']) == 0, sku
        assert max(int(row['Fit on two']), int(row['Minimum'])) <= buy <= int(row['Listed stock']), sku
        assert buy*Decimal(row['Unit USD']) == Decimal(row['Subtotal USD']), sku
        total += Decimal(row['Subtotal USD'])
    print(f'{column} — {len(expected)} fitted, {len(priced)} order lines, USD {total:.4f} for two')
    return pos


def check_mixed():
    """One Full and one AnalogOnly, sharing order minimums and terminal packs."""
    name = 'lcsc-2-2026-12-26.csv'
    full = index(ROOT/name, 'LCSC code')
    analog = index(ROOT/'analog-only'/name, 'LCSC code')
    mixed = index(ROOT/'mixed'/name, 'LCSC code')
    order = index(ROOT/'mixed'/'lcsc-import-2-2026-12-26.csv', 'LCSC Part Number')
    assert set(analog) <= set(full) == set(mixed) == set(order)
    total = Decimal(0)
    for code, line in mixed.items():
        f, a = full[code], analog.get(code, {})
        assert line['Full references'] == f['References']
        assert line['AnalogOnly references'] == a.get('References', '')
        assert line['Manufacturer part number'] == f['Manufacturer part number']
        assert line['Footprint'] == f['Footprint']
        required = int(line['Fit on two'])
        assert 2*required == int(f['Fit on two']) + int(a.get('Fit on two', 0))
        buy = int(line['Buy'])
        assert buy == int(order[code]['Quantity']) and buy % int(line['Pack multiple']) == 0
        assert max(required, int(line['Minimum'])) <= buy <= int(line['Listed stock'])
        assert buy*Decimal(line['Unit USD']) == Decimal(line['Subtotal USD'])
        total += Decimal(line['Subtotal USD'])
    print(f'One of each — {len(mixed)} order lines, USD {total:.4f} for two')


def main():
    if not __debug__:
        raise RuntimeError('Run without -O so validation is enabled')
    matrix = index(ROOT/'assembly-variants.csv', 'Reference')
    required = {'U13': 'C2157745', 'U16': 'C1850367', 'R89': 'C861215',
                'R34': 'C17168', 'R85': 'C273794', 'R71': 'C25135',
                'R80': 'C728580', 'R81': 'C852397'}
    for ref, sku in required.items():
        assert matrix[ref]['LCSC'] == sku, f'Review thermal and watchdog inputs for {ref}'
    check_mixed()
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        full = check_build(tmp, matrix, 'Full', ROOT)
        analog = check_build(tmp, matrix, 'Analog only', ROOT/'analog-only', 'AnalogOnly')
        assert all(full[r] == p for r, p in analog.items())
        assert {'R54', 'R3', 'C9', 'D3', 'R72', 'R73', 'C34', 'D21', 'U1', 'U3',
                'U5', 'U6', 'U13', 'U14', 'U15', 'R89', 'Q1', 'Q3', 'Q4'} <= analog.keys()
        check_nets(tmp, set(analog))


if __name__ == '__main__':
    main()
