"""Screen saved KiCad 10 copper for acute inside corners on all four layers.

The two probe radii are local design checks, not fabrication tolerances.
Inspect exported Gerbers with the board house before manufacture.
"""

from collections import defaultdict
from json import loads
from math import atan2, degrees, hypot, sqrt
from pathlib import Path
from runpy import run_path

import pcbnew as pcb


power = run_path(str(Path(__file__).with_name('verify-power-routing.py')))
check, xy = power['check'], power['xy']
LAYERS = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu)


def check_style(board):
    config = loads(power['BOARD'].with_suffix('.kicad_pro').read_text())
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


if __name__ == '__main__':
    board = pcb.LoadBoard(str(power['BOARD']))
    check_style(board)
    print('Straight 45° or orthogonal tracks, teardrops off')
    check_corners(board)
