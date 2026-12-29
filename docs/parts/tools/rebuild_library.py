#!/usr/bin/env python3
"""Assemble the library from per-component sources.

Uses only the Python standard library. Run from any directory.
"""
import json
import shutil
from pathlib import Path
from sexpr import Atom, parse, dump, children

ROOT = Path(__file__).resolve().parents[1]
LIB = 'GatewayMissing'

def main():
    symbols = {}
    footprints = {}
    for meta in sorted((ROOT / 'components').glob('*/data.json')):
        data = json.loads(meta.read_text())
        src = (meta.parent / data['symbol_file']).resolve()
        for symbol in children(parse(src.read_text()), 'symbol'):
            name = symbol[1]
            if name in symbols and symbols[name] != symbol:
                raise ValueError(f'Conflicting symbol {name}')
            symbols[name] = symbol
        src = (meta.parent / data['footprint_file']).resolve()
        if src.name in footprints and footprints[src.name].read_bytes() != src.read_bytes():
            raise ValueError(f'Conflicting footprint {src.name}')
        footprints[src.name] = src
    combined = [Atom('kicad_symbol_lib'), [Atom('version'), Atom('20251024')],
                [Atom('generator'), 'gateway_components']]
    combined.extend(symbols[name] for name in sorted(symbols))
    (ROOT / (LIB + '.kicad_sym')).write_text(dump(combined) + '\n')
    dest = ROOT / (LIB + '.pretty')
    dest.mkdir(exist_ok=True)
    for name, source in footprints.items():
        shutil.copyfile(source, dest / name)
    print(f'Assembled {len(symbols)} symbols and {len(footprints)} footprints')

if __name__ == '__main__':
    main()
