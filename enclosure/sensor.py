"""Bosch PST-F 1 (026154401F), external visual reference in millimetres.

Z=0 is the underside of the hex. The probe points down, the receptacle up.
Use the Bosch drawing for interfaces. This is not a manufacturing model.
"""
from argparse import ArgumentParser
from math import sqrt
from pathlib import Path

import cadquery as cq
import trimesh as tm

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / "reference"
OVERALL = 52.4
TIP = -14 - 4.94
RIM = TIP + OVERALL
FLATS = 27.0
BASE = 12.55
SOCKET_FLOOR = 17.8
PINS = [(-1.88, 2.15), (1.88, -4.3), (1.88, 0), (1.88, 4.3)]  # 2, 3, 4, 5


def turned(section):
    return (cq.Workplane("XZ").polyline(section).close()
            .revolve(360, (0, 0), (0, 1)))


def metal():
    # The turned profile follows the waist, shoulder, cone and protruding tip.
    boss = turned([(0, TIP), (1.02, TIP), (1.16, TIP+.12), (1.32, -14.68),
                   (1.40, -14.36), (1.58, -14.14), (1.94, -14), (3.28, -14),
                   (3.54, -13.91), (4.31, -13.12), (4.31, -12.98),
                   (4.28, -12.95), (4.28, -12.89), (4.31, -12.86),
                   (4.31, -10.3), (4.39, -10.22), (4.39, -3.94),
                   (4.33, -3.85), (4.33, -2.45), (4.39, -2.16),
                   (4.58, -1.96), (4.89, -1.85), (7.60, -1.85),
                   (7.75, -1.70), (7.75, -1.56), (7.68, -1.51),
                   (7.68, -1.42), (7.75, -1.37), (7.75, -.45),
                   (7.82, -.21), (8.05, 0), (0, 0)])
    for x, y in ((0, 2.65), (0, -2.65), (2.65, 0)):
        bore = cq.Workplane("XY", origin=(x, y, -14.2)).circle(.44).extrude(3)
        boss = boss.cut(bore)
    wrench = (cq.Workplane("XY").polygon(6, FLATS * 2 / sqrt(3)).extrude(4)
              .edges("|Z").fillet(3).edges("not |Z").fillet(.15))
    neck = turned([(0, 4), (13, 4), (13, 4.23), (12.92, 4.31),
                   (12.15, 4.31), (12.04, 4.42), (12.04, 6.96), (0, 6.96)])
    return boss.union(wrench).union(neck)


def thread():
    # One helical ridge, truncated crest and root. Cosmetic runouts.
    path = cq.Wire.makeHelix(pitch=1, height=5.38, radius=4.39)
    return (cq.Workplane("XZ").polyline([(4.39, -.423), (5, -.071),
                                         (5, .071), (4.39, .423)]).close()
            .sweep(path, isFrenet=True).translate((0, 0, -9.78)))


def shroud(r, z0, z1):
    # Offset a four-point centre polygon to get the Code B curved profile.
    centres = [(-2.36, -1.46), (2.36, -3.9), (2.36, 3.9), (-2.36, 1.46)]
    return (cq.Workplane("XY", origin=(0, 0, z0)).polyline(centres)
            .close().offset2D(r).extrude(z1-z0))


def housing():
    flange = (cq.Workplane("XY", origin=(0, 0, 6.96)).circle(13)
              .extrude(BASE - 6.96).edges(">Z").fillet(.48)
              .edges("<Z").fillet(.1))
    # Shallow circular recesses next to the socket, visible in the end view.
    for sign in (-1, 1):
        recess = cq.Workplane("XY", origin=(sign*10.48, 0, BASE-.22))
        flange = flange.cut(recess.circle(1.48).extrude(.4))
    shell = shroud(6, BASE, RIM).cut(shroud(4.65, SOCKET_FLOOR, RIM+1))
    shell = shell.edges(">Z").fillet(.27)
    latch = (cq.Workplane("XZ", origin=(0, 1.52, 0))
             .polyline([(8.1, 23), (9.75, 23), (9.75, 25.7),
                        (9.18, 26.4), (8.1, 26.4)])
             .close().extrude(3.04).edges().fillet(.23))
    shell = shell.union(latch).union(latch.mirror("YZ"))
    # Estimated key and pin pedestal heights, seen from the mating end.
    for x, y, w, h, angle in [(6.43, 2.5, 1.98, 1.2, 0), (6.43, -2.5, 1.98, 1.2, 0),
                              (2.2, 7.94, 1.2, 2.3, 0), (2.2, -7.94, 1.2, 2.3, 0),
                              (-6.36, 0, 2, 1.2, 0), (-1.7, 6, 1.2, 2.2, 27)]:
        rib = (cq.Workplane("XY").box(w, h, 5, centered=(True, True, False))
               .edges(">Z").chamfer(.3).rotate((0, 0, 0), (0, 0, 1), angle))
        shell = shell.union(rib.translate((x, y, SOCKET_FLOOR-.2)))
    for x, y in PINS:
        pad = cq.Workplane("XY", origin=(x, y, SOCKET_FLOOR-.2))
        shell = shell.union(pad.box(1.65, 2.2, 1.1, centered=(True, True, False))
                            .edges(">Z").chamfer(.3))
    return flange.union(shell)


def contacts():
    blades = []
    for x, y in PINS:
        blade = (cq.Workplane("XY", origin=(x, y, SOCKET_FLOOR+.9))
                 .box(.62, 1.23, 9.8, centered=(True, True, False))
                 .edges(">Z").chamfer(.19).edges("|Z").fillet(.055))
        blades.append(blade.val())
    return cq.Workplane(obj=cq.Compound.makeCompound(blades))


def build(meshes=None):
    REFERENCE.mkdir(exist_ok=True)
    model = cq.Assembly(name="PST-F-1")
    for make, color in [(metal, (.79, .77, .70)), (thread, (.8, .77, .71)),
                        (housing, (.145, .145, .15)), (contacts, (.85, .72, .46))]:
        name = "steel" if make is metal else make.__name__
        part = make().val()
        assert part.isValid(), name
        model.add(part, name=name, color=cq.Color(*color))
        if meshes:
            meshes.mkdir(exist_ok=True, parents=True)
            path = meshes / f"{name}.stl"
            if not part.exportStl(str(path), .005, .07, relative=False):
                raise OSError(path)
            mesh = tm.load_mesh(path)
            mesh.update_faces(mesh.nondegenerate_faces())
            assert mesh.is_volume, name
            mesh.export(path)
    target = REFERENCE / "bosch-pst-f-1.step"
    model.export(str(target))
    # Strip the trailing blanks from Open Cascade's wrapped STEP records.
    target.write_bytes(b"\n".join(row.rstrip() for row in target.read_bytes().splitlines()) + b"\n")
    solids = cq.importers.importStep(str(target)).solids().vals()
    assert len(solids) == 7 and all(s.isValid() for s in solids)
    bounds = cq.Compound.makeCompound(solids).BoundingBox()
    print("PST-F 1, mm", *(round(v, 3) for v in (bounds.xlen, bounds.ylen, bounds.zlen)))
    assert abs(bounds.ylen-FLATS) < .001 and abs(bounds.zlen-OVERALL) < .001
    assert abs(bounds.zmin - TIP) < .001 and abs(bounds.zmax - RIM) < .001
    shank, ridge, body, *blades = sorted(solids, key=lambda s: s.BoundingBox().zmin)
    assert abs(shank.BoundingBox().ylen - FLATS) < .001
    assert abs(ridge.BoundingBox().xlen - 10) < .005
    assert abs(body.BoundingBox().xlen - 26) < .001
    centres = [(round(s.Center().x, 2), round(s.Center().y, 2)) for s in blades]
    assert sorted(centres) == sorted(PINS)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--meshes", type=Path, help="Optional directory for render meshes")
    build(parser.parse_args().meshes)
