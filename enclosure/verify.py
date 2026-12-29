"""Reopen delivered parts and check nominal interfaces in millimetres."""
from math import pi

import cadquery as cq
import manifold3d as md
import numpy as np
import sexpdata
import trimesh as tm

from cases import BOARD, CAD, CENTRES, DISPLAY_PLATE, LED_X, LED_Y, PLATE, PRINT


def fields(node, key):
    return [v for v in node if isinstance(v, list) and str(v[0]) == key]


def first(node, key):
    return fields(node, key)[0][1:]


def check_board():
    # Use the saved design rather than a placement export that could be stale.
    pcb = sexpdata.loads(BOARD.read_text())
    outline, = fields(pcb, "gr_rect")
    assert first(outline, "layer") == ["Edge.Cuts"]
    assert first(outline, "start") == [48.9, 48.5] and first(outline, "end") == [118.9, 100.5]
    assert first(first(pcb, "general"), "thickness") == [.8]
    fp = {first(f, "property")[1]: f for f in fields(pcb, "footprint")}
    for ref, xy in {"J1": [50.5, 61], "J2": [50.5, 76.25], "J3": [114.55, 76]}.items():
        assert first(fp[ref], "at") == [*xy, -90]
    for i, (x, y) in enumerate([(53, 52), (114.8, 52), (114.8, 97), (53, 97)], 1):
        hole = fp[f"H{i}"]
        assert first(hole, "at")[:2] == [x, y]
        assert first(first(hole, "pad"), "drill") == [2.7]
    lights = []
    for ref in ("D31", "D27", "D28", "D29", "D30"):
        x, y = first(fp[ref], "at")[:2]
        lights.append((round(x-83.9, 3), round(74.5-y, 3)))
    assert lights == [(x, LED_Y) for x in LED_X]
    return lights


def mesh_solid(mesh):
    assert mesh.is_volume and mesh.body_count == 1
    solid = md.Manifold(md.Mesh(mesh.vertices.astype("float32"), mesh.faces.astype("uint32")))
    assert solid.status() == md.Error.NoError
    return solid


def box(x, y, a, b, low, high):
    return md.Manifold.cube((a, b, high-low)).translate((x-a/2, y-b/2, low))


def board(w, h, z, thickness, dx, dy, drill):
    panel = box(0, 0, w, h, z, z+thickness)
    for x in (-dx, dx):
        for y in (-dy, dy):
            hole = md.Manifold.cylinder(thickness+2, drill/2, quality=80)
            panel -= hole.translate((x, y, z-1))
    return panel


def clear(a, b, feature):
    volume = (a ^ b).volume()
    assert abs(volume) < .001, (feature, volume)


def check_pair(base, lid, tall, blank, components):
    lower, upper = mesh_solid(base), mesh_solid(lid)
    clear(lower, upper, "closed shells")
    # The seated assembly has 0.20 mm of axial play. On further withdrawal
    # every hook must run into its window sill unless the user depresses it.
    clear(lower, upper.translate((0, 0, .19)), "latch play")
    catches = (lower ^ upper.translate((0, 0, .65))).decompose()
    assert len([c for c in catches if c.volume() > .001]) == (4 if tall == 19.4 else 2)
    clear(lower, blank, "PCB and locating pins")
    clear(upper, blank, "PCB and stops")
    for label, item in components.items():
        clear(upper, item, label)
        clear(lower, item, label)

    # Sweep the lid vertically. Only the flexible barbs should engage.
    # Mask their outward tips instead of assuming a material stiffness.
    is_pcb = tall == 19.4
    for side in (-1, 1):
        if is_pcb:
            for x in (-14, 19.1):
                lower -= box(x, side*29, 7.1, 1, 12.6, 15)
        else:
            lower -= box(side*22.2, 6, 1, 4.6, .9, 2.7)
            # Gauge the 1.3 mm leaf-spring relief and the free end. The
            # 0.45 mm radial engagement must fit within that travel.
            clear(lower, box(side*19.25, 4, .9, 9, -.1, 2.7), "spring relief")
            clear(lower, box(side*20.8, 9.05, 2.1, 1, -.1, 2.7), "release slot")
    for dz in np.arange(.5, tall, .5):
        clear(lower, upper.translate((0, 0, dz)), f"insertion at {dz}")


def verify():
    if BOARD.exists():
        lights = check_board()
    else:
        print("Standalone kit: live PCB unavailable, using rev.1.0.1 nominal coordinates")
        lights = [(x, -23.0) for x in (-5.4, 1.6, 8.6, 15.6, 22.6)]
    plate = tm.load_scene(PLATE)
    assert set(plate.geometry) == set(CENTRES)
    display = tm.load_scene(DISPLAY_PLATE)
    assert set(display.geometry) == {"oled-back", "oled-bezel"}
    parts = {}
    for name, center in CENTRES.items():
        part = tm.load_mesh(PRINT / (name+".stl"))
        assert abs(part.bounds[0, 2]) < .001
        other = plate.geometry[name]
        assert other.is_volume and other.body_count == 1
        np.testing.assert_allclose(other.vertices, part.vertices + [*center, 0], atol=.0001)
        np.testing.assert_array_equal(other.faces, part.faces)
        if name in display.geometry:
            compact = display.geometry[name]
            offset = [30, 28 if name == "oled-back" else 77, 0]
            np.testing.assert_allclose(compact.vertices, part.vertices + offset, atol=.0001)
            np.testing.assert_array_equal(compact.faces, part.faces)
        if name.endswith(("cover", "bezel")):
            part.apply_transform(tm.transformations.rotation_matrix(pi, [1, 0, 0]))
            part.apply_translation([0, 0, 19.4 if name.startswith("gateway") else 9.0])
        parts[name] = part
        print(name, "STL and plate agree", part.extents.round(3), "mm")

    for name, size in [("gateway", (78.8, 60.8, 19.4)), ("oled", (46, 41.6, 9.0))]:
        model = cq.importers.importStep(str(CAD / (name+".step")))
        solids = model.solids().vals()
        assert len(solids) == 2 and all(s.isValid() for s in solids)
        assert solids[0].intersect(solids[1]).Volume() < .001
        pair = [p for k, p in parts.items() if k.startswith(name)]
        np.testing.assert_allclose(tm.util.concatenate(pair).extents, size, atol=.001)
        for solid, mesh in zip(sorted(solids, key=lambda s: s.Volume()), sorted(pair, key=lambda m: m.volume)):
            bb = solid.BoundingBox()
            np.testing.assert_allclose([bb.xmin, bb.ymin, bb.zmin], mesh.bounds[0], atol=.002)
            np.testing.assert_allclose([bb.xmax, bb.ymax, bb.zmax], mesh.bounds[1], atol=.002)
            assert abs(solid.Volume()/mesh.volume - 1) < .001
        print(name, "STEP pair valid, no overlap", size)

    pcb = board(70, 52, 4, .8, 30.9, 22.5, 2.7)
    # Simplified mated plug envelopes extended beyond the wall. Include a
    # height allowance for unlatching and a 1 mm limit over the LED resistors.
    check_pair(parts["gateway-tray"], parts["gateway-cover"], 19.4, pcb, {
        "J1": box(-39, 13.5, 22, 7.15, 4.8, 16.15),
        "J2": box(-39, -1.75, 22, 13.15, 4.8, 16.15),
        "J3": box(38.3, -1.5, 16, 12, 4.8, 9.5),
        "lamp row": box(8.6, -23, 34, 3, 4.8, 5.8),
    })
    cover = mesh_solid(parts["gateway-cover"])
    # Continuous roof across the former legend, with no recessed strip.
    flat = box(8.1, -16.3, 39, 5, 17.01, 19.399)
    assert (flat - cover).volume() < .001, "mark above LED windows"
    for x, y in lights:
        # A continuous 2.98 mm gauge through a nominal 3 mm throat.
        clear(cover,
              md.Manifold.cylinder(16, 1.49, quality=80).translate((x, y, 4.8)), f"LED {x}")

    oled = board(42.4, 38, 4.2, 1, 18.7, 16.5, 3)
    check_pair(parts["oled-back"], parts["oled-bezel"], 9, oled, {
        "glass": box(0, 0, 42.24, 27.42, 5.2, 6.96),
        "view": box(.005, 1.855, 35.05, 17.51, 6.56, 10),
        "socket": box(0, 17, 18.28, 2.70, -12, 4.2),
        "solder tails": box(0, 17, 18.28, 2.70, 5.2, 7.2),
        "rear parts": box(0, 0, 28, 32, 1.7, 4.2),
        "folded tail": box(0, -17, 14, 4, 1.7, 7.2),
    })
    # Check the largest centred board outline and thickness against the
    # shell over the full insertion stroke. No inward barb may catch it.
    bezel = mesh_solid(parts["oled-bezel"])
    clear(bezel, box(0, 0, 42.9, 38.5, -1, 5.5), "maximum board insertion")
    # The entire lower chin must be continuous to the front surface.
    chin = box(0, -15, 41, 9, 8, 8.999)
    assert (chin - bezel).volume() < .001, "mark on plain bezel"
    print("Nominal insertion, board, ports, windows and module envelopes clear.")


if __name__ == "__main__":
    verify()
