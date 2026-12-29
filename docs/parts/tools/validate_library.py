#!/usr/bin/env python3
"""Validate pin bindings and custom physical geometry. Requires Shapely 2.x.

These checks do not establish solderability, electrical performance, or a
manufacturing release. Native KiCad import/export is checked separately.
"""
import json
from itertools import combinations
from pathlib import Path
from shapely.geometry import box, Polygon, LineString
from shapely.affinity import rotate
from sexpr import parse, children, one

ROOT = Path(__file__).resolve().parents[1]

def rect_pad(p):
    a = one(p, 'at'); x, y = map(float, a[1:3])
    w, h = map(float, one(p, 'size')[1:3])
    shape = box(x-w/2, y-h/2, x+w/2, y+h/2)
    return rotate(shape, -float(a[3]) if len(a)>3 else 0, origin=(x,y))

def pins(symbol):
    return {str(one(p, 'number')[1]): (str(one(p, 'name')[1]), str(p[1]))
            for unit in children(symbol, 'symbol') for p in children(unit, 'pin')}

def main():
    syms = {s[1]: s for s in children(parse((ROOT/'GatewayMissing.kicad_sym').read_text()), 'symbol')}
    assert set(syms) == {'STM32G031G8U3','505567-0271','505567-0671','NCV4274CDT50RKG','NCV4274CDT33RKG','TLV7031QDCKRQ1','VOMA617A-3X001T','SM8S24CA','STPS1H100AY','TLE42502GHTSA1','BAT54S-QR','TL431AQDBZRQ1','SMBJ24A-Q'}
    checked = []
    for meta in sorted((ROOT/'components').glob('*/data.json')):
        d = json.loads(meta.read_text()); name = d['symbol']; s = syms[name]
        assert not children(s, 'extends'), name
        src = (meta.parent/d['symbol_file']).resolve()
        assert one(parse(src.read_text()), 'symbol') == s, name
        fp_src = (meta.parent/d['footprint_file']).resolve()
        fp = ROOT/'GatewayMissing.pretty'/fp_src.name
        assert fp.read_bytes() == fp_src.read_bytes(), name
        f = parse(fp.read_text())
        pin_map = pins(s)
        pads = {str(p[1]) for p in children(f,'pad') if p[1]}
        assert set(pin_map) == pads, (name, pin_map, pads)
        props = {p[1]:p[2] for p in children(s,'property')}
        assert props['Footprint'] == 'GatewayMissing:'+f[1], name
        assert props['MPN'] == d.get('orderable',d['mpn']) == name == props['Value'], name
        assert props['Datasheet'].startswith('https://'), name
        assert {p['reference']:(p['pin_name'],p['electrical_type']) for p in d['pads']} == pin_map, name
        checked.append({'symbol':name, 'numbered_pins':len(pads), 'footprint':f[1], 'result':'PASS'})

    # Electrical maps independently transcribed from manufacturers' pin tables.
    for n in ('NCV4274CDT50RKG','NCV4274CDT33RKG'):
        assert pins(syms[n]) == {'1':('IN','power_in'),'2':('GND','power_in'),'3':('OUT','power_out')}
    assert pins(syms['TLE42502GHTSA1']) == {'1':('ADJ/EN','input'),'2':('GND','power_in'),'3':('IN','power_in'),'4':('OUT','power_out'),'5':('GND','power_in')}
    assert pins(syms['TLV7031QDCKRQ1']) == {'1':('','output'),'2':('V-','power_in'),'3':('+','input'),'4':('-','input'),'5':('V+','power_in')}
    assert pins(syms['BAT54S-QR']) == {'1':('A1','passive'),'2':('K2','passive'),'3':('K1/A2','passive')}
    assert pins(syms['TL431AQDBZRQ1']) == {'1':('K','passive'),'2':('REF','passive'),'3':('A','passive')}
    assert pins(syms['SMBJ24A-Q']) == {'1':('K','passive'),'2':('A','passive')}
    mcu_names = ['PC14','PC15','VDD','VSS','PF2','PA0','PA1','PA2','PA3','PA4','PA5','PA6','PA7','PB0','PB1','PA8','PC6','PA9/PA11','PA10/PA12','PA13','PA14','PA15','PB3','PB4','PB5','PB6','PB7','PB8']
    assert {n:v[0] for n,v in pins(syms['STM32G031G8U3']).items()} == {str(i+1):v for i,v in enumerate(mcu_names)}
    assert pins(syms['STPS1H100AY']) == {'1':('K','passive'),'2':('A','passive')}
    assert pins(syms['SM8S24CA']) == {'1':('A1','passive'),'2':('A2','passive')}

    geometry = []
    for mp in sorted((ROOT/'kicad-footprints').glob('*/data.json')):
        d = json.loads(mp.read_text())
        if not d['custom']: continue
        file = next(mp.parent.glob('*.kicad_mod')); f = parse(file.read_text())
        ps = children(f,'pad'); cu = [(p,rect_pad(p)) for p in ps if 'F.Cu' in one(p,'layers')]
        cy = next(r for r in children(f,'fp_rect') if one(r,'layer')[1]=='F.CrtYd')
        court = box(*map(float,one(cy,'start')[1:]),*map(float,one(cy,'end')[1:]))
        assert all(court.covers(g) for _,g in cu), file.name
        distances = [a.distance(b) for (_,a),(_,b) in combinations(cu,2)]
        assert min(distances) >= .2-1e-8, (file.name, distances)
        for zone in children(f,'zone'):
            polygon = Polygon([tuple(map(float,pt[1:])) for pt in one(one(zone,'polygon'),'pts')[1:]])
            assert polygon.is_valid and polygon.area>0, file.name
            assert all(polygon.intersection(g).area<1e-8 for _,g in cu), file.name
        silk_clearances = []
        for line in children(f,'fp_line'):
            if one(line,'layer')[1] != 'F.SilkS': continue
            segment = LineString([tuple(map(float,one(line,t)[1:])) for t in ('start','end')])
            width = float(one(one(line,'stroke'),'width')[1])
            silk_clearances.extend(segment.distance(g)-width/2 for _,g in cu)
        assert min(silk_clearances) >= .2-1e-8, (file.name,min(silk_clearances))
        if f[1].startswith('Molex_'):
            numbered = sorted(((int(p[1]),p) for p in ps if p[1]))
            xs = [float(one(p,'at')[1]) for _,p in numbered]
            assert all(abs(a-b-1.25)<1e-8 for a,b in zip(xs,xs[1:])), file.name
            assert xs[0] == max(xs), 'Pin 1 must be rightmost, component side'
            assert sum(not p[1] for p,_ in cu) == 2
        if f[1] == 'Liown_SM8S_DO-218AB':
            large = next(g for p,g in cu if p[1]=='2')
            paste = [rect_pad(p) for p in ps if list(one(p,'layers')[1:])==['F.Paste']]
            assert len(paste)==9 and all(large.covers(g) for g in paste)
            assert all(a.intersection(b).area<1e-8 for a,b in combinations(paste,2))
            coverage = sum(g.area for g in paste)/large.area
            assert .75 < coverage < .76
        geometry.append({'footprint':f[1], 'min_copper_gap_mm':round(min(distances),5),
                         'min_silk_to_copper_mm':round(min(silk_clearances),5),
                         'courtyard_enclosure':'PASS', 'keepout_pad_nonoverlap':'PASS', 'result':'PASS'})
    report = {'pin_and_binding_checks':checked,'custom_geometry_checks':geometry,
              'scope':'Library data only; no circuit ERC, routed-board DRC, thermal or assembly qualification.'}
    (ROOT/'validation-geometry.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'PASS: {len(checked)} symbol/footprint bindings and {len(geometry)} custom footprints')

if __name__ == '__main__':
    main()
