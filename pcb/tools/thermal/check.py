"""Check the solver against a slab and inspect the saved PCB discretization."""
import json
from pathlib import Path
import sys

import numpy as np
from model import Board, LAYERS, K_FR4


def slab():
    # Uniform heater, adiabatic edges. One face loses heat directly, the
    # other through the entire stack. This has a 1D analytic solution.
    box = [[0, 0], [4, 0], [4, 3], [0, 3]]
    data = dict(bounds=[0, 0, 4, 3], holes=[], pads={"P.1": [box]},
                copper={layer: [(1, box)] for layer in LAYERS},
                stack={"F.Mask": .015, "B.Mask": .015, "F.Cu": .035, "B.Cu": .035,
                       "In1.Cu": .015, "In2.Cu": .015, "dielectric 1": .2,
                       "dielectric 2": .27, "dielectric 3": .2})
    board = Board(data, .2)
    power, h, area = .003, 10., 12e-6
    resistance = .00067/(K_FR4*area)
    outside = 1/(h*area)
    top = power/(1/outside + 1/(resistance+outside))
    bottom = top*outside/(resistance+outside)
    t, _, _, _, _ = board.solve({"P.1": power}, h, {})
    assert np.allclose(t[:board.size], top, atol=1e-5, rtol=0)
    assert np.allclose(t[-board.size:], bottom, atol=1e-5, rtol=0)
    print(f"Slab passed, front/back rise {top:.6f}/{bottom:.6f} K")


def area(points):
    x, y = np.array(points).T
    return .5*abs(x @ np.roll(y, 1) - y @ np.roll(x, 1))


def inspect(geometry):
    board = Board(geometry, .1)
    holes = sum(np.pi*(d/2)**2 for _, _, d in geometry["holes"])
    for layer, raster in zip(LAYERS, board.copper_area):
        actual = sum(s*area(p) for s, p in geometry["copper"][layer]) - holes
        print(f"{layer} polygon {actual:.2f} vs raster {raster:.2f} mm²")
        assert abs(actual-raster) < .001*actual
    # A uniform board with no boundary sinks must have zero net heat flux.
    assert abs(board.matrix @ np.ones(4*board.size)).max() < 1e-12
    assert (board.matrix-board.matrix.T).nnz == 0


if __name__ == "__main__":
    slab()
    inspect(json.loads(Path(sys.argv[1]).read_text()))
