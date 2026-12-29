"""Steady conduction in the saved four-layer board. Geometry in mm, physics in SI."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import cg
import pyamg

LAYERS = ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")
K_CU, K_FR4, K_MASK = 380., 0.30, 0.20


def scan(polygons, origin, shape, step):
    """Scan signed outlines on rows of subpixel centers, with half-open edge rules."""
    edges = np.zeros(shape, np.int16)
    for sign, pts in polygons:
        x, y = ((np.asarray(pts) - origin) / step).T
        dx, dy = np.roll(x, -1) - x, np.roll(y, -1) - y
        direction = np.sign(x @ dy - y @ dx)
        starts = np.clip(np.ceil(y - .5).astype(int), 0, shape[0])
        ends = np.roll(starts, -1)
        n = abs(ends - starts)
        if not n.any():
            continue
        i = np.repeat(np.arange(len(n)), n)
        row = np.arange(len(i)) + (np.minimum(starts, ends) + n - n.cumsum())[i]
        xcross = x[i] + dx[i] * ((row + .5 - y[i]) / dy[i])
        col = np.maximum(0, np.ceil(xcross - .5).astype(int))
        inside = col < shape[1]
        delta = -sign * direction * np.sign(dy[i[inside]])
        np.add.at(edges, (row[inside], col[inside]), delta.astype(np.int16))
    np.cumsum(edges, axis=1, out=edges)
    assert edges.min() >= 0
    return edges > 0


class Board:
    def __init__(self, data, pitch, plating_um=20, k_fr4=K_FR4):
        self.data, self.pitch = data, pitch
        x0, y0, x1, y1 = data["bounds"]
        self.origin = np.array([x0, y0])
        self.nx, self.ny = np.rint([(x1 - x0) / pitch, (y1 - y0) / pitch]).astype(int)
        assert np.allclose([self.nx * pitch, self.ny * pitch], [x1 - x0, y1 - y0])
        self.ns = max(6, int(round(pitch / .0125)))
        self.step = pitch / self.ns
        self.shape = self.ny * self.ns, self.nx * self.ns
        self.contacts = {}
        # Remove finished drill apertures on every layer and from cooling faces.
        solid = np.ones(self.shape, bool)
        barrel = np.zeros((self.ny, self.nx))
        angle = np.arange(256) * 2 * np.pi / 256
        unit = np.array([np.cos(angle), np.sin(angle)])
        for x, y, d in data["holes"]:
            center = np.array([x, y]) - self.origin
            cx, cy = center / self.step - .5
            r = d / (2 * self.step)
            iy, ix = np.ogrid[int(cy-r):int(cy+r)+2, int(cx-r):int(cx+r)+2]
            solid[iy, ix] &= (iy - cy)**2 + (ix - cx)**2 > r*r
            # Conduct through plated wall, in parallel with laminate. Place each
            # arc on the first ring of material, not across the drilled void.
            rim = center[:, None] + unit * (d / 2 + self.step)
            a, b = np.floor(rim / pitch).astype(int)
            np.add.at(barrel, (b, a), np.pi * d * 1e-3 * plating_um * 1e-6 / len(angle))

        self.solid = solid
        self.area = self.fractions(solid) * (pitch * 1e-3)**2
        ok = self.area > 0
        assert np.all(ok[barrel > 0])
        self.active = ok
        self.size = int(ok.sum())
        ids = np.full(ok.shape, -1, np.int32)
        ids[ok] = np.arange(self.size)
        stack = data["stack"]
        cu = np.array([stack[l] for l in LAYERS]) * .001
        gaps = np.array([stack[f"dielectric {i}"] for i in [1, 2, 3]]) * .001
        mask = np.array([stack["F.Mask"], 0, 0, stack["B.Mask"]]) * .001
        fr = (np.r_[gaps, 0] + np.r_[0, gaps]) / 2
        self.sink = np.zeros(4 * self.size)
        self.sink[:self.size] = self.sink[-self.size:] = self.area[ok]
        i, j, weights = [], [], []

        def edge(u, v, g):
            i.append(u)
            j.append(v)
            weights.append(g)

        # Each sheet owns half of the dielectric on either side. Each square
        # edge has width/length = 1. Average conducting fraction along the face.
        self.copper_area = []
        substrate = self.faces(solid)
        for z, name in enumerate(LAYERS):
            metal = scan(data["copper"][name], self.origin, self.shape, self.step) & solid
            self.copper_area.append(float(metal.sum() * self.step**2))
            for axis, face in enumerate(self.faces(metal)):
                u, v = (ids[:-1], ids[1:]) if axis == 0 else (ids[:, :-1], ids[:, 1:])
                valid = (u >= 0) & (v >= 0)
                g = K_CU * cu[z] * face + (k_fr4 * fr[z] + K_MASK * mask[z]) * substrate[axis]
                edge(u[valid] + z*self.size, v[valid] + z*self.size, g[valid])
            if z < 3:
                length = gaps[z] + (cu[z] + cu[z+1]) / 2
                g = k_fr4 * self.area / gaps[z] + K_CU * barrel / length
                edge(ids[ok] + z*self.size, ids[ok] + (z+1)*self.size, g[ok])

        idx, jdx, w = map(np.concatenate, (i, j, weights))
        upper = sparse.csr_matrix((w, (idx, jdx)), shape=(4*self.size, 4*self.size))
        graph = upper + upper.T
        self.matrix = sparse.diags(np.asarray(graph.sum(axis=1)).ravel(), format="csr") - graph
        self.operator_key = None

    def fractions(self, image):
        n = self.ns
        return image.reshape(image.shape[0]//n, n, image.shape[1]//n, n).mean((1, 3))

    def faces(self, image):
        n = self.ns
        vertical = image[n::n] & image[n-1:-1:n]
        horizontal = image[:, n::n] & image[:, n-1:-1:n]
        return (vertical.reshape(self.ny-1, self.nx, n).mean(2),
                horizontal.reshape(self.ny, n, self.nx-1).mean(1))

    def contact(self, ref):
        """Return front node ids, area weights and physical land area in mm²."""
        if ref not in self.contacts:
            pads = [(1, p) for key, polygons in self.data["pads"].items()
                    if key == ref or key.startswith(ref + ".") for p in polygons]
            pts = (np.concatenate([p for _, p in pads]) - self.origin) / self.pitch
            x, y = np.floor(pts.min(0)).astype(int)
            w, h = np.ceil(pts.max(0)).astype(int) - [x, y]
            n = self.ns
            land = scan(pads, self.origin + np.array([x, y])*self.pitch, (h*n, w*n), self.step)
            land &= self.solid[y*n:(y+h)*n, x*n:(x+w)*n]
            weights = np.zeros_like(self.area)
            weights[y:y+h, x:x+w] = self.fractions(land)
            a = weights[self.active]
            ix = np.flatnonzero(a)
            assert a.sum() > 0
            self.contacts[ref] = ix, a[ix] / a.sum(), float(a.sum() * self.pitch**2)
        return self.contacts[ref]

    def package(self, parts):
        """Add one junction node per populated IC, coupled to its actual lands.

        parts maps reference to (effective resistance, land conductance fractions).
        Each land conducts according to its local temperature. An isolated land
        cannot be forced to accept a fixed share of heat from a cooler junction.
        """
        links = {}
        for ref, (resistance, mix) in parts.items():
            assert abs(sum(mix.values())-1) < 1e-8
            ids, shares = [], []
            for key, fraction in mix.items():
                idx, weights, _ = self.contact(key)
                ids.append(idx)
                shares.append(weights*fraction)
            links[ref] = np.concatenate(ids), np.concatenate(shares), resistance
        return links

    def solve(self, watts, h, parts):
        links = self.package(parts)
        n = len(self.sink)
        sink = np.pad(self.sink*h, (0, len(links)))
        key = (h, parts)
        if self.operator_key != key:
            # Put thermal conductances between the die and all its contact cells.
            r, c, g = [], [], []
            for j, (idx, share, resistance) in enumerate(links.values()):
                r.extend(idx)
                c.extend([j]*len(idx))
                g.extend(share/resistance)
            leads = sparse.csr_matrix((g, (r, c)), shape=(n, len(links)))
            diag = sink + np.r_[np.asarray(leads.sum(axis=1)).ravel(),
                                np.asarray(leads.sum(axis=0)).ravel()]
            self.operator = sparse.bmat([[self.matrix, -leads], [-leads.T, None]],
                                        format="csr") + sparse.diags(diag, format="csr")
            hierarchy = pyamg.ruge_stuben_solver(self.operator, max_coarse=96)
            self.precondition = hierarchy.aspreconditioner()
            self.operator_key = key
        rhs = np.zeros_like(sink)
        for ref, power in watts.items():
            if ref in links:
                rhs[n+list(links).index(ref)] += power
            else:
                idx, weights, _ = self.contact(ref)
                rhs[idx] += power * weights
        assert abs(rhs.sum() - sum(watts.values())) < 1e-10
        x0 = np.full_like(rhs, rhs.sum() / sink.sum())
        count = []

        def iteration(_):
            count.append(1)

        rise, info = cg(self.operator, rhs, M=self.precondition, x0=x0, rtol=2e-8,
                        maxiter=300, callback=iteration)
        error = abs(sink @ rise - rhs.sum())
        residual = np.linalg.norm(self.operator @ rise - rhs) / np.linalg.norm(rhs)
        if info or error > 1e-6 or residual > 1e-6 or rise.min() <= 0:
            raise RuntimeError((info, error, residual, rise.min()))
        readings = {}
        for j, (name, (idx, share, resistance)) in enumerate(links.items()):
            land, junction = rise[idx] @ share, rise[n+j]
            assert abs(junction-land-resistance*watts[name]) < 1e-5
            readings[name] = (land, junction)
        return rise[:n], readings, error, residual, len(count)
