"""Estimate local copper temperatures at fitted parts from existing thermal runs.

Use the same Python environment as thermal/simulate.py. Pass its extracted
JSON and the directory containing the corresponding .npy files, in that order.
"""
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'thermal'))
from model import Board

REFS = ('D13 D14 D15 D16 D22 J1 J2 J3 U3 U4 U5 U6 U8 U10 U14 U15 U16 U17 L1 '
        'Q3 D1 D2 C6 C40 C41 C42 C43 C44 C45 C46 C47 R89').split()


def main(geometry, results):
    data = json.loads(geometry.read_text())
    pcb = ROOT/'oil-pressure-gateway-placement.kicad_pcb'
    if hashlib.sha256(pcb.read_bytes()).hexdigest() != data['sha256']:
        raise ValueError('Extract the matching PCB first')
    with (ROOT/'assembly-variants.csv').open() as f:
        fit = {r['Reference']: r for r in csv.DictReader(f)}
    with (results/'results.csv').open() as f:
        rows = {(r['case'], r['build']): r for r in csv.DictReader(f)}
    board = Board(data, .1)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['case', 'build', 'local_air_C', 'reference', 'mean_lands_C'])
    for case in ('hot', 'adverse', 'charging', 'sensor_limit'):
        for build, key in [('Full', 'Full'), ('AnalogOnly', 'Analog only')]:
            row = rows[case, build]
            t = np.load(results/f'{case}-{build}.npy')[board.active]
            if abs(t.max()-float(row['front_max_C'])) > .001:
                raise ValueError('Inconsistent temperature grid')
            for ref in REFS:
                if fit[ref][key] == 'FIT':
                    ix, w, _ = board.contact(ref)
                    writer.writerow([case, build, row['ambient_C'], ref, f'{w@t[ix]:.1f}'])


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
