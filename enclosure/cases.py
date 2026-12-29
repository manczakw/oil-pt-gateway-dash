"""OIL LINK screwless cases. Millimetres, front view, +Z towards the reader.

Build in assembly coordinates around each PCB centre. Only the STL writer
turns the covers face-down. See README.md for sources and tolerance limits.
"""

from dataclasses import dataclass
from pathlib import Path

import cadquery as cq
import trimesh as tm

HERE = Path(__file__).resolve().parent
PRINT = HERE / "parts"
BOARD = HERE.parent / "pcb" / "OIL-LINK.kicad_pcb"
CAD = HERE / "production" if BOARD.exists() else HERE / "step"
PLATE = PRINT / "OIL-LINK-1.0.1.3mf"
DISPLAY_PLATE = PRINT / "oled-compact.3mf"
# Two columns, in print orientation, with at least 7 mm of separation.
CENTRES = {"gateway-tray": (48, 42), "gateway-cover": (48, 111),
           "oled-back": (121, 42), "oled-bezel": (121, 111)}
WALL = 1.9
FIT = 0.25                # per face, sliding guides and relaxed springs
FLOOR = 2.0
ROOF = 2.4
BUTTON = 7.0
Z_PLAY = 0.20             # latch to lower window edge
FONT = "DejaVu Sans"
LED_X = (-5.4, 1.6, 8.6, 15.6, 22.6)
LED_Y = -23.0


@dataclass(frozen=True)
class Case:
    board: tuple          # width, height, thickness
    holes: tuple          # absolute X and Y ordinates of 4 hole centres
    seat: float           # PCB back face above print bed
    seam: float
    top: float
    lift: float           # free Z at the pad with the seam closed
    hooks: tuple          # X coordinates on the two long walls
    blade: float
    catch: float          # engagement past inner wall
    shoulder: float       # base Z of barb
    side: float           # PCB edge to inner wall at clips

    @property
    def inside(self):
        return tuple(v + 2 * self.side for v in self.board[:2])

    @property
    def outside(self):
        return tuple(v + 2 * WALL for v in self.inside)


PCB = Case((70, 52, 0.8), (30.9, 22.5), 4, 4, 19.4, .25, (-14, 19.1), 1.35, .55, 12.6, 2.5)
# Viewed from the component side, Y grows upwards. Plain rectangular openings
# through the split let the assembled connectors move vertically with the tray.
PORTS = [(-1, 13.50, 10.4), (-1, -1.75, 16.4), (1, -1.50, 16.8)]


def block(w, d, z0, z1, x=0, y=0, radius=0):
    b = cq.Workplane("XY").box(w, d, z1-z0, centered=(True, True, False))
    if radius:
        b = b.edges("|Z").fillet(radius)
    return b.translate((x, y, z0))


def post(d, z0, z1, x, y):
    return cq.Workplane("XY").center(x, y).circle(d/2).extrude(z1-z0).translate((0, 0, z0))


def corners(spec):
    a, b = spec.holes
    return [(x, y) for x in (-a, a) for y in (-b, b)]


def shell(spec, front):
    """Open shell with an outside edge bevel and a fine seam on both halves."""
    a, b = (spec.seam, spec.top) if front else (0, spec.seam)
    lo, hi = (a-1, b-ROOF) if front else (FLOOR, b+1)
    body = block(*spec.outside, a, b, radius=4.2)
    body = body.faces(">Z" if front else "<Z").edges().chamfer(.65)
    body = body.faces("<Z" if front else ">Z").edges().chamfer(.25)
    return body.cut(block(*spec.inside, lo, hi, radius=4.2-WALL))


def opposed(feature):
    yield feature.mirror("XZ")
    yield feature


def latch_features(spec, front):
    """Cantilever with a support-free 45° barb, or its release window."""
    wall = spec.inside[1]/2
    outer = wall - FIT
    inner = outer - spec.blade
    dz = FIT + spec.catch
    z = spec.shoulder
    for x in spec.hooks:
        if front:
            shape = block(BUTTON + .9, WALL + 2, z+FIT-Z_PLAY, z+dz+1.5, x, wall+WALL/2)
        else:
            profile = [(inner, FLOOR-.4), (outer, FLOOR-.4), (outer, z),
                       (outer+dz, z+dz), (outer+dz, z+dz+.4),
                       (outer-.05, z+2*dz+.65), (inner, z+2*dz+.65)]
            shape = (cq.Workplane("YZ").polyline(profile).close()
                     .extrude(BUTTON).translate((x-BUTTON/2, 0, 0)))
        yield from opposed(shape)


def back(spec):
    tray = shell(spec, False)
    # Give the outside of each root space to blend into the floor. A
    # narrow slit here could fuse the flexure to the base rim during printing.
    wall = spec.inside[1]/2
    for pos in spec.hooks:
        slot = block(BUTTON+2, 1.2, FLOOR, spec.seam+1, pos, wall)
        for relief in opposed(slot):
            tray = tray.cut(relief)
    for clip in latch_features(spec, False):
        tray = tray.union(clip)
    # Round off the blade roots to ease bending across the layer lines.
    class Root(cq.Selector):
        def filter(self, edges):
            return [e for e in edges if abs(e.Center().z - FLOOR) < .001
                    and abs(e.Length() - BUTTON) < .001]

    tray = tray.edges(Root()).fillet(.60)
    # Opposed lead-in guides register both axes. Keep the port paths open.
    for axis, length in enumerate(spec.inside):
        span = spec.board[1-axis]/2
        for sign in (-1, 1):
            for end in (-1, 1):
                along = end * (span - (4 if axis == 0 else 5))
                y = sign * (length/2 - FIT - .65)
                w, d, x = 4, 1.3, along
                if axis == 0:
                    x, y, w, d = y, along, d, w
                guide = block(w, d, FLOOR-.3, spec.seam+1.8, x, y)
                tray = tray.union(guide.edges(">Z").chamfer(.45))
    for x, y in corners(spec):
        tray = tray.union(post(5.2, FLOOR-.25, spec.seat, x, y))
        pin = post(2.2, spec.seat-.2, spec.seat+2.2, x, y)
        tray = tray.union(pin.edges(">Z").chamfer(.4))
    return tray


def front(spec):
    body = shell(spec, True)
    for cut in latch_features(spec, True):
        body = body.cut(cut)
    stop = spec.seat + spec.board[2] + spec.lift
    for x, y in corners(spec):
        # Annular stops over mounting pads. The locating pins enter the bores.
        sleeve = post(5.2, stop, spec.top-ROOF+.2, x, y)
        body = body.union(sleeve.cut(post(3.4, stop-.2, stop+2.8, x, y)))
    return body


def indicators(body):
    # The five separate tubes print vertically. Resistive neighbours sit
    # under the rims, so the rims stop 1.6 mm above the nominal PCB top.
    z = PCB.seat + PCB.board[2] + 1.6
    for x in LED_X:
        tube = cq.Solid.makeCone(2.55, 3.2, PCB.top-ROOF+.2-z, cq.Vector(x, LED_Y, z))
        body = body.union(tube)
        # A long taper widens the view while maintaining a separate 3 mm
        # throat at the PCB. The extra 45 degree chamfer catches the light.
        opening = cq.Solid.makeCone(1.5, 2.35, PCB.top-z, cq.Vector(x, LED_Y, z))
        flare = cq.Solid.makeCone(2.25, 2.80, .55, cq.Vector(x, LED_Y, PCB.top-.55))
        body = body.cut(opening).cut(flare)
    return body


def badge(body, x, y, scale):
    """Small debossed pulse drop derived from the board's graphic motif."""
    drop = (cq.Workplane("XY").moveTo(0, 5.5).lineTo(-3.2, .30)
            .threePointArc((0, -5.2), (3.2, .30)).close().extrude(.8))
    pulse = [(-5, -.8), (-1.6, -.8), (-.55, 1.7), (.55, -1.6),
             (1.1, -.8), (5, -.8), (5, -1.65), (1.55, -1.65),
             (.25, -3.55), (-.65, -.65), (-1.0, -1.65), (-5, -1.65)]
    stamp = drop.cut(cq.Workplane("XY").polyline(pulse).close().extrude(1))
    mark = stamp.val().scale(scale)
    return body.cut(mark.translate((x, y, body.val().BoundingBox().zmax-.60*scale)))


def gateway_cover():
    body = front(PCB)
    for side, y, width in PORTS:
        body = body.cut(block(6, width, PCB.seam-1, PCB.top-ROOF, side*38, y))
    # J3 protrudes only 2.7 mm when mated. Scoop the roof above its latch.
    body = body.cut(post(15, PCB.seam-1, PCB.top+1, 40.4, -1.5))
    body = indicators(body)
    # Short air slots above the input and the buck.
    for y in (18.6, 22.6):
        for x in (-19.5, -6.5, 6.5, 19.5):
            body = body.cut(block(11, 1.8, PCB.top-ROOF-1, PCB.top+1, x, y, .88))
    body = badge(body, -17.5, 2, 1.12)
    name = cq.Workplane("XY").text("OIL LINK", 7.0, 1, font=FONT, kind="bold")
    bb = name.val().BoundingBox()
    return body.cut(name.translate((5-bb.center.x, 2-bb.center.y, PCB.top-.6)))


# The display has a single perimeter wall. Clips run along the plane of
# the flush back so their flex travel does not increase the shell width.
OLED_SIZE = (46.0, 41.6, 9.0)
SKIN = 1.2                       # front, sides and back
POCKET = (43.6, 39.2)           # 0.60 nominal gap on each board edge
SEAT = 4.2                      # 3 mm to underside of module
PADS = [(x, y) for x in (-18.7, 18.7) for y in (-16.5, 16.5)]


def oled_back():
    # .25 sliding fit per face. Four flush ears seat directly against the
    # shell to prevent the PCB or the glass from becoming the hard stop.
    half = POCKET[0]/2 - FIT
    plate = block(2*half, POCKET[1]-2*FIT, 0, SKIN, radius=.8)
    for x in (-14.4, 14.4):
        for y in (-19.8, 19.8):
            plate = plate.union(block(4.6, 2, 0, SKIN, x, y))

    # U slot at top for the rear-facing M20 receptacle. A small recessed
    # alignment mark points to pin 1 when viewed from behind.
    plate = plate.cut(block(21.6, 7, -1, 2, 0, 17.6, .65))
    mark = [(-11.6, 17), (-14, 18.3), (-14, 15.7)]
    plate = plate.cut(cq.Workplane("XY").polyline(mark).close().extrude(.4))

    for x, y in PADS:
        plate = plate.union(post(4.4, 1, SEAT, x, y))
        if x*y < 0:
            pin = post(2, SEAT-.2, SEAT+1.9, x, y)
            plate = plate.union(pin.edges(">Z").chamfer(.35))

    # Two in-plane leaf springs. Round-ended relief slots keep the tips
    # free to move inward without sharing space with the rear components.
    cut = block(1.3, 21.6, -1, 4, half-2.25, -1.1, .64)
    cut = cut.union(block(4, 1.3, -1, 4, half-.25, 9.05))
    spring = block(1.6, 20.3, .9, 2.6, half-.8, -1.75)
    # Back face on bed. Sloped lead-in and a short retaining shoulder.
    barb = [(half-.1, .85), (half, .95), (half+.45, 1.4),
            (half+.7, 1.4), (half+.7, 1.8), (half-.1, 2.6)]
    hook = cq.Workplane("XZ", origin=(0, 8.2, 0)).polyline(barb).close().extrude(4.4)
    plate = plate.cut(cut).union(spring).union(hook)
    return plate.cut(cut.mirror("YZ")).union(spring.mirror("YZ")).union(hook.mirror("YZ"))


def bezel():
    w, h, top = OLED_SIZE
    face = block(w, h, 0, top, radius=2)
    face = face.edges(">Z").chamfer(.4)
    face = face.cut(block(*POCKET, -1, top-SKIN, radius=.65))
    for x in (-14.4, 14.4):
        for y in (-19.8, 19.8):
            face = face.cut(block(5.2, 3, -1, SKIN, x, y))
    for x in (-22.4, 22.4):
        face = face.cut(block(3, 5.4, 1, 3, x, 6))

    # Bearing faces lie on the corner pads, clipped back from the glass.
    stop = SEAT + 1.45
    for x, y in PADS:
        rest = post(4.4, stop, top-SKIN+.1, x, y)
        rest = rest.cut(block(46, 31.6, stop-.1, top))
        face = face.union(rest.cut(post(3.1, stop-.2, top, x, y)))

    # Active image is 1.855 mm above centre, viewed with header at the top.
    face = face.cut(block(38.6, 21.3, top-2, top+1, .005, 1.855, 1.0))
    rim = cq.selectors.BoxSelector((-19.5, -9, top-.1), (19.5, 12.7, top+.1))
    return face.edges(rim).chamfer(.8)


def models():
    return {"gateway-tray": back(PCB), "gateway-cover": gateway_cover(),
            "oled-back": oled_back(), "oled-bezel": bezel()}


def build():
    PRINT.mkdir(exist_ok=True)
    CAD.mkdir(parents=True, exist_ok=True)
    plate = tm.Scene()
    display = tm.Scene()
    assemblies = {name: cq.Assembly(name=name) for name in ("gateway", "oled")}
    for name, part in models().items():
        solid, = part.solids().vals()
        if not solid.isValid():
            raise ValueError(f"{name} has invalid geometry")
        assemblies[name.split("-")[0]].add(solid, name=name)
        if name.endswith(("cover", "bezel")):
            solid = solid.rotate((0, 0, 0), (1, 0, 0), 180)
            solid = solid.translate((0, 0, -solid.BoundingBox().zmin))
        path = PRINT / f"{name}.stl"
        if not solid.exportStl(str(path), .015, .10, relative=False):
            raise OSError(name)

        # Build the plate from the delivered meshes, with no slicer profile.
        mesh = tm.load_mesh(path)
        if not mesh.is_volume or abs(mesh.volume / solid.Volume() - 1) > .001:
            raise ValueError(f"{name} did not survive the STL conversion")
        if name.startswith("oled"):
            position = (30, 28 if name == "oled-back" else 77, 0)
            display.add_geometry(mesh.copy().apply_translation(position), node_name=name, geom_name=name)
        mesh.apply_translation((*CENTRES[name], 0))
        plate.add_geometry(mesh, node_name=name, geom_name=name)
        print(f"{name}: {solid.Volume()/1000:.2f} cm³")
    plate.export(PLATE)
    display.export(DISPLAY_PLATE)
    for name, pair in assemblies.items():
        pair.export(str(CAD / f"{name}.step"))


if __name__ == "__main__":
    build()
