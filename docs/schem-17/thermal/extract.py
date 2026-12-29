"""Export the saved KiCad copper for the four-layer thermal model. Run in pcbnew Python."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

import pcbnew as pcb

geometry = runpy.run_path(str(Path(__file__).resolve().parents[1] / "verify-corners.py"))
xy = geometry["xy"]


def points(chain):
    return [xy(chain.CPoint(i)) for i in range(chain.PointCount())]


def extract(filename):
    data = filename.read_bytes()
    text = data.decode()
    board = pcb.LoadBoard(str(filename.resolve()))
    rect, = [g for g in board.GetDrawings() if g.GetLayer() == pcb.Edge_Cuts]
    assert rect.GetShape() == pcb.SHAPE_T_RECT
    bounds = [*xy(rect.GetStart()), *xy(rect.GetEnd())]
    stack = {name: float(t) for name, t in re.findall(
        r'\(layer "([^"]+)"\s+\(type "(?:copper|core|prepreg|[^"]+ Solder Mask)"\)'
        r'(?:\s+\(color "[^"]+"\))?\s+\(thickness ([\d.]+)\)', text)}
    assert len(stack) == 9 and abs(sum(stack.values()) - .8) < .001
    assert all(z.GetIsRuleArea() or z.IsFilled() for z in board.Zones())
    copper = {board.GetLayerName(layer): [(sign, points(chain)) for _, chain, sign
                                         in geometry["boundaries"](board, layer)]
              for layer in geometry["LAYERS"]}
    holes, pads, positions = [], {}, {}
    for t in board.GetTracks():
        if t.Type() == pcb.PCB_VIA_T:
            assert t.GetViaType() == pcb.VIATYPE_THROUGH
            holes.append([*xy(t.GetPosition()), t.GetDrillValue() / 1e6])
    vias = len(holes)
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        positions[ref] = xy(fp.GetPosition())
        for pad in fp.Pads():
            drill = pad.GetDrillSize()
            if drill.x:
                assert drill.x == drill.y and pad.GetAttribute() == pcb.PAD_ATTRIB_PTH
                holes.append([*xy(pad.GetPosition()), drill.x / 1e6])
            if not pad.GetNumber() or not pad.IsOnLayer(pcb.F_Cu):
                continue
            poly = pcb.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(poly, pcb.F_Cu, 0, 500, pcb.ERROR_INSIDE)
            key = ref + "." + pad.GetNumber()
            pads.setdefault(key, []).extend(points(poly.COutline(i)) for i in range(poly.OutlineCount()))
    print(filename, bounds, stack, vias, "vias,", len(holes) - vias, "PTH")
    return dict(sha256=hashlib.sha256(data).hexdigest(), bounds=bounds, stack=stack,
                copper=copper, holes=holes, vias=vias, pads=pads, positions=positions)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(extract(Path(sys.argv[1])), separators=(",", ":")))
