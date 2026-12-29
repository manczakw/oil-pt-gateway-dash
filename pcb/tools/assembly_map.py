"""Top-side locator, using the native PCB's pad bounds and front courtyards."""
from collections import defaultdict
from html import escape

import pcbnew as pcb

from verify import CONNECTORS, DEBUG_DNP


def box(b):
    return [x/1e6 for x in (b.GetX(), b.GetY(), b.GetRight(), b.GetBottom())]


def assembly_map(board, name, fit, labels, output):
    full = name == 'FULL'
    title = name
    headers = fit.keys() & CONNECTORS
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1840" height="1320" viewBox="0 0 92 66">',
             f'<title>OIL LINK rev.1.0.1 · SCHEM-18 · Bench Rev J · {title} assembly map</title>',
             '<style>text{font-family:DejaVu Sans,sans-serif;fill:#13374a} .ref{font-family:DejaVu Sans Mono,monospace;font-weight:bold} .part:hover .site{fill:#fff0aa;stroke:#c48e00} .part:hover .ref{fill:#632800}</style>',
             '<rect width="92" height="66" fill="#fafaf7"/>']
    add = lines.append

    def text(x, y, msg, size=.67, bold=400, anchor='start', extra=''):
        add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{bold}" {extra}>{escape(msg)}</text>')

    text(2.4,2.1,'OIL LINK    rev.1.0.1    •    SCHEM–18    /    BENCH REV J',.72,700)
    text(2.4,4.4,f'{title}   /   Top assembly',1.64,700)
    text(72.4,4.25,'70 × 52 mm     /     Component side     /     J1 at upper left',.75,500,'end')
    add('<g transform="translate(-46.5 -42.5)">')
    add('<rect x="48.9" y="48.5" width="70" height="52" stroke="#1b433e" stroke-width=".15" fill="#143d3d"/>')
    groups = defaultdict(list)
    leds = {'D31': 'Open command', 'D27': 'Protected input', 'D28': '5 V',
            'D29': '3.3 V', 'D30': 'PB5 debug'}
    links = dict(zip((f'R{i}' for i in range(126, 132)),
                     ('Pressure A low', 'Pressure A high', 'Pressure B low',
                      'Sensor current low', 'Sensor supply low', 'Sensor supply high')))
    empty = {'R133': 'U3 sensor eFuse shutdown',
             'R136': 'Bypasses U3 protection',
             'R137': 'Forces RAW_OK low'}
    assert empty.keys() == DEBUG_DNP.keys() and empty.keys().isdisjoint(fit)
    assert ('F2' in fit) == ('R16' in fit) == full
    assert links.keys() <= fit.keys()
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith(('FID', 'H')):
            x,y = fp.GetPosition()
            hole = ref.startswith('H')
            add(f'<circle cx="{x/1e6}" cy="{y/1e6}" r="{2.7 if hole else .5}" fill="#9ab3ad"/>')
            if hole:
                add(f'<circle cx="{x/1e6}" cy="{y/1e6}" r="1.35" fill="#fafaf7"/>')
            continue
        groups[fit.get(ref,{}).get('MPN','')].append(fp)
    for code, members in groups.items():
        add('<g class="part">' if code else '<g>')
        for f in members:
            r = f.GetReference()
            f.BuildCourtyardCaches()
            boundary = f.GetCourtyard(pcb.F_CrtYd)
            l,t,h,u = box(boundary.BBox() if boundary.OutlineCount() else f.GetBoundingBox(False,False))
            l,t,h,u = max(l,48.95)+.045,t+.045,min(h,118.85)-.045,u-.045
            x,y,w,d = (l+h)/2,(t+u)/2,h-l,u-t
            label = f"{r} · {labels[code]} · {code}" if code else f'{r} · Leave empty'
            fill = '#254d4d' if not code else '#83decc' if r[0] in 'UQ' else '#d8e6e2'
            if r in headers:
                fill = '#a4cbee'
                label += ' · Fit the mating header'
            if r in links:
                fill = '#ffdb83'
                label += f' · {links[r]} · Fit on both builds · Pad 2 to RAW_OK'
            if r in empty:
                fill = '#6e3239'
                label = f'{r} · EMPTY · {empty[r]} · No paste'
            elif code and r == 'R16':
                label += ' · 3.3 V output link · Fit after buck checks'
            if code and r in leds:
                fill = '#ffb9b1' if r == 'D31' else '#a7ed99'
                label += f' · {leds[r]} · Pad 1 is the cathode'
            add(f'<g><title>{escape(label)}</title>')
            style = f'class="site" fill="{fill}" stroke="#476966" stroke-width=".035"'
            if r in ('J1', 'J2'):
                # The stepped tails clear D1 and D5. Their bounding boxes overlap.
                assert boundary.OutlineCount() == 1
                points = ' '.join(f'{max(48.95, pt.x/1e6)},{pt.y/1e6}'
                                  for pt in boundary.Outline(0).CPoints())
                add(f'<polygon {style} points="{points}"/>')
            else:
                add(f'<rect {style} x="{l}" y="{t}" width="{w}" height="{d}" rx=".08"/>')
            for p in f.Pads():
                if not p.IsOnLayer(pcb.F_Cu):
                    continue
                a,b,c,e = box(p.GetBoundingBox())
                num = p.GetNumber()
                first = num == '1' and r[0] in 'UJQD'
                color = '#ffae34' if first and code else '#90b4b1' if code else '#345b5a'
                if r in links:
                    color = '#ecc070' if num == '1' else '#ffdb83'
                if r in empty:
                    color = '#88434c'
                add(f'<rect x="{a}" y="{b}" width="{c-a}" height="{e-b}" rx=".045" fill="{color}"/>')
                if code and r in leds and first:
                    # Mirror the cathode stripe on the LED footprint's silkscreen.
                    if abs((a+c)/2-x) > abs((b+e)/2-y):
                        edge = h-.12 if (a+c)/2 > x else l+.12
                        ends = edge, t+.09, edge, u-.09
                    else:
                        edge = u-.12 if (b+e)/2 > y else t+.12
                        ends = l+.09, edge, h-.09, edge
                    add(f'<line x1="{ends[0]}" y1="{ends[1]}" x2="{ends[2]}" y2="{ends[3]}" '
                        'stroke="#13374a" stroke-width=".08"/>')
                if r[0] == 'J' and num:
                    text((a+c)/2,(b+e)/2+.21,num,.60,700,'middle',
                         'style="fill:#d7e4e0"' if not code else '')
            if r in ('J1','J2','J3','J4'):
                x,y = {'J1':(53,61),'J2':(53,76.25),'J3':(116.7,76),'J4':(98.6,60.9)}[r]
            vertical = d>w*1.17 and w<2.8
            size = min(1.34 if r[0]=='J' else 1.03 if r[0] in 'UL' else .74,
                       (d if vertical else w)*1.44/len(r),(w if vertical else d)*.70)
            if r == 'J4':
                size=.65
            ink = '#ffffff' if r in empty else '#c0d0c9' if not code else '#062831'
            rotate = f'transform="rotate(-90 {x} {y})"' if vertical else ''
            text(x,y+size*.34,r,size,700,'middle',f'class="ref" style="fill:{ink}" {rotate}')
            add('</g>')
        add('</g>')
    add('</g>')
    text(74.5,7.1,'WITH HEADERS   /   BENCH',.73,700)
    text(74.5,9.3,f'{len(fit)} parts',1.34,700)
    text(74.5,10.65,f'{len(fit)-len(headers)} without headers',.74)
    if full:
        text(74.5,11.85,'Fit R16 after buck checks',.73,700,extra='style="fill:#176039"')
    parts = [('U1','Analog 5 V'),('U3','Sensor eFuse'),('U5','Pressure checks'),('U6','Isolated switch'),
             ('U13','2.5 V reference'),('U14','Restart timer'),('U15','Current monitor'),('U18','Supply monitor'),
             ('F2','Buck input PTC'),('U16','Fixed 3.3 V buck'),
             ('U4','MCU'),('U8','Analog switch'),('U10','OLED switch')]
    y=13.1
    for ref,role in parts:
        if ref in fit:
            text(74.5,y,ref,.75,700)
            text(77.25,y,role,.72)
            y += 1.20 if full else 1.85
    text(74.5,29.2,'LEDS   /   PAD 1 = CATHODE',.70,700)
    y = 30.45
    for r, role in leds.items():
        if r in fit:
            red = r == 'D31'
            text(74.5,y,r,.74,700)
            text(77.25,y,('Red' if red else 'Green') + ' · ' + role,.71,600,
                 extra='style="fill:#a02520"' if red else 'style="fill:#176039"')
            y += 1.11 if full else 1.65
    text(74.5,37.3,'LEAVE EMPTY',.73,700,extra='style="fill:#6e3239"')
    text(74.5,38.5,'J4 • R49 • R66 • R111',.75)
    text(74.5,39.7,'R133 • R136 • R137',.73,700,extra='style="fill:#6e3239"')
    if not full:
        text(74.5,41,'Omit F2, R16 and all dim sites.',.73,700,extra='style="fill:#6e3239"')
    text(74.5,42.4,'J2   /   TOP VIEW',.73,700)
    for i, (a,b) in enumerate([('3    +5 V','6    GND'),('2    Pressure','5    NTC'),('1    Return','4    Signal')]):
        text(74.5,44.1+1.5*i,a,.7)
        text(81.25,44.1+1.5*i,b,.7)
    text(74.5,49.05,'1 and 4 are the isolated pair.',.68)
    text(74.5,50.43,'Keep 1 separate from 6.',.68)
    text(74.5,54.1,'J1   /   FUSED INPUT',.73,700)
    text(74.5,55.8,'1    Ignition      2    GND',.72)
    add('<rect x="74.5" y="57.15" width="1" height=".86" fill="#a4cbee"/>')
    text(75.95,57.85,'Fit ' + ', '.join(sorted(headers)) + ' headers.',.74,700)
    for x, color, label in [(2.4,'#83decc','IC or transistor'),(16.2,'#bececb','Other fitted part'),
                             (30.4,'#ffae34','Pad 1 on U, Q, D and J'),(48.5,'#254d4d','Leave empty'),
                             (59,'#ffdb83','R126–R131   /   Fit all six RAW_OK links'),
                             (78.5,'#6e3239','EMPTY   /   No paste')]:
        add(f'<rect x="{x}" y="60.25" width="1" height=".86" fill="{color}"/>')
        text(x+1.4,61,label,.74,600)
    text(2.4,63.4,'Hover to find matching parts. Verify polarity and pin 1 against the device drawing. Pad outlines are simplified.',.77)
    text(89.5,63.4,'28 DEC 2026',.72,700,'end')
    add('</svg>')
    (output / f'{name}-assembly.svg').write_text('\n'.join(lines)+'\n',encoding='utf-8')
