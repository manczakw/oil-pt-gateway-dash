"""Simulate both SCHEM-17 populations, checking sources against the assembly CSV."""
import argparse
import csv
from dataclasses import dataclass, replace
import json
from pathlib import Path

import numpy as np
from model import Board


# Include 0.7 mA extra allowance after lowering R71. High-side PFM rail
# screen includes resistor tolerance and 100 K drift, rounded upward.
ON_BOARD = .0182
BUCK_OUT = 5.18


@dataclass(frozen=True)
class Case:
    name: str
    vin: float = 16.0             # V after D2
    ambient: float = 80.
    h: float = 10.                # W/(m² K) on each side, combined heat transfer
    sensor: float = .0125         # A at J2
    display: float = .050         # A at J3
    iq2: float = .002
    eta: float = .70
    switch_only: bool = False


hot = Case("hot")
poor = replace(hot, name="weak", h=5.)
adverse = replace(poor, name="adverse", eta=.55, iq2=.005)
loaded = replace(adverse, name="heavy", sensor=.0315, display=.095, iq2=.015)
CASES = [
    hot, replace(hot, name="charging", vin=14.4, eta=.73),
    replace(hot, name="high_eta", eta=.85), replace(hot, name="low_eta", eta=.55),
    replace(hot, name="better_cooling", h=15.), poor, adverse,
    replace(adverse, name="high_iq", iq2=.015),
    replace(hot, name="hot_switch", switch_only=True),
    replace(adverse, name="switch_pad", switch_only=True),
    replace(hot, name="sensor_limit", sensor=.0315),
    replace(hot, name="limit_nominal", sensor=.022925),
    replace(adverse, name="high_line", vin=18.5),
    loaded, replace(loaded, name="overload", vin=18.5),
]


def losses(c, full):
    """Power dissipated on this PCB, watts. Exclude both remote loads."""
    ia = ON_BOARD + c.sensor
    iq1 = .002
    p = {"U1": (c.vin-4.95)*ia + c.vin*iq1, "R39": c.vin**2/560e3}
    # Approximate powered optocoupler state. Keep the 18.2 mA board budget
    # fixed while R89/U3 I²R loss rises with sensor current.
    p.update({"R7": .020, "U6.1": .0035, "U6.2": .0035, "U5": .008,
              "U15": .0025, "U13": .0045, "R71": .0044, "D20": .0014,
              "R80": .000192, "R81": .000904,
              "R74": .0035, "R110": .0017, "R75": .0014,
              "R89": (c.sensor+.0035)**2, "U3": .00495+.8*(c.sensor+.0025)**2})
    # Assign unresolved analog current to active devices and bias networks.
    vsensor_loss = (c.sensor+.0035) + .8*(c.sensor+.0025)
    other = ON_BOARD*4.95 + c.sensor*vsensor_loss - (sum(p.values()) - p["U1"] - p["R39"])
    assert other > 0
    for part, weight in {"U5": .3, "U14": .1, "R6": .1, "R14": .1, "U15": .1,
                         "R26": .05, "R76": .05, "R78": .05, "R4": .05, "R72": .1}.items():
        p[part] = p.get(part, 0) + other*weight
    ifuse = 0.
    if full:
        logic = .012
        i2 = logic + c.display
        p["U2"] = (BUCK_OUT-3.23)*i2 + BUCK_OUT*c.iq2
        p["U4"], p["U8"] = 3.23*logic*.95, 3.23*logic*.05
        p["U10"] = .1*c.display**2
        p["R96"] = BUCK_OUT**2/124900
        pout = BUCK_OUT*(i2+c.iq2) + p["R96"]
        converter = pout*(1/c.eta-1)
        p["L1"] = converter*(0 if c.switch_only else .05)
        p["U16"] = converter-p["L1"]
        for ref, ohms in {"R18": 110e3, "R98": 1e6, "R99": 192e3,
                          "R103": 120e3}.items():
            p[ref] = c.vin**2/ohms
        ifuse = pout/(c.eta*c.vin) + c.vin/120e3
        p["U17"] = c.vin*.00035 + .8*ifuse**2
    # Check that all on-board heat and both harness loads balance the input
    # power. Use net power into the off-board loads after series drops.
    remote = c.sensor*(4.95-vsensor_loss)
    input_current = ia + iq1 + c.vin/560e3
    if full:
        remote += c.display*(3.23-.1*c.display)
        input_current += (ifuse + .00035 + .8*ifuse**2/c.vin
                          + c.vin*(1/110e3+1/1e6+1/192e3))
    assert abs(sum(p.values())+remote-c.vin*input_current) < 1e-10
    p["D2"] = .60*input_current
    return p


def packages(board, full, switch_only):
    # Effective tab resistance includes 0.10 mm solder at 50 W/mK.
    def tab(land, theta):
        area = board.contact(land)[2]
        return theta + .0001/(50 * area * 1e-6), {land: 1.}

    parts = {"U1": tab("U1.4", 11.5), "U13": (57.7, {"U13": 1.})}
    if full:
        parts["U2"] = tab("U2.2", 5.8)
        # Exposed land is switch copper. Bracket unknown lead-frame heat split.
        # NC pin 3 has an external SW strap and no internal die connection.
        mix = {"U16.12": 1.} if switch_only else {"U16.12": .6, "U16.1": .1, "U16.11": .1,
                                                  "U16.2": .1, "U16.10": .1}
        parts["U16"] = 23.3, mix
    return parts


def reading(board, c, full, watts, out):
    parts = packages(board, full, c.switch_only)
    rise, readings, err, residual, iterations = board.solve(watts, c.h, parts)
    t = rise + c.ambient
    row = dict(case=c.name, build="Full" if full else "AnalogOnly", pitch_mm=board.pitch,
               ambient_C=c.ambient, V_prot=c.vin, h_W_m2K=c.h,
               analog_mA=(ON_BOARD+c.sensor)*1000, digital_mA=(.012+c.display)*1000 if full else 0,
               U2_ig_mA=c.iq2*1000 if full else "", efficiency=c.eta if full else "",
               board_W=sum(watts.values()), D2_W=watts["D2"], L1_W=watts.get("L1", ""),
               front_max_C=t[:board.size].max(), rear_max_C=t[-board.size:].max())
    for name in ("U1", "U2", "U16", "U13"):
        row[name+"_W"] = watts.get(name, "")
        pad = junction = ""
        if name in readings:
            pad, junction = (v+c.ambient for v in readings[name])
        row[name+"_land_C"] = pad
        row[name+"_Tj_C"] = junction
    row.update(balance_W=f"{err:.2e}", relative_residual=f"{residual:.2e}", iterations=iterations)
    print(c.name, row["build"], *(f"{row[x+'_Tj_C']:.2f}" if row[x+'_Tj_C'] else "-"
                                for x in ["U1", "U2", "U16", "U13"]), flush=True)
    label = c.name+"-"+row["build"]
    front = np.full(board.active.shape, np.nan, np.float32)
    front[board.active] = t[:board.size]
    np.save(out/(label+".npy"), front)
    (out/(label+".json")).write_text(json.dumps(watts, indent=2, sort_keys=True))
    return {k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pitch", type=float, default=.1)
    parser.add_argument("--cases", nargs="+", choices=[c.name for c in CASES])
    parser.add_argument("--build", choices=["Full", "AnalogOnly"])
    parser.add_argument("--plating", type=float, default=20, help="barrel wall thickness in µm")
    parser.add_argument("--fr4", type=float, default=.30, help="FR4 conductivity in W/(m K)")
    parser.add_argument("--heavy-copper", action="store_true",
                        help="hypothetical 70/35/35/70 µm copper, same dielectric spacing")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    path = Path(__file__).resolve().parents[1] / "assembly-variants.csv"
    with path.open() as f:
        parts = list(csv.DictReader(f))
    fitted = {flag: {p["Reference"] for p in parts if p[col] == "FIT"}
              for flag, col in [(False, "Analog only"), (True, "Full")]}
    assert [len(fitted[b]) for b in (True, False)] == [176, 96]
    data = json.loads(args.geometry.read_text())
    if args.heavy_copper:
        data["stack"].update({"F.Cu": .070, "In1.Cu": .035, "In2.Cu": .035, "B.Cu": .070})
    board = Board(data, args.pitch, args.plating, args.fr4)
    print("stack in mm", data["stack"], "plating in µm", args.plating, "FR4 k", args.fr4)
    print(data["sha256"], board.size*4, "nodes", board.copper_area, flush=True)
    with (args.output/"results.csv").open("w") as f:
        writer = None
        for full in [True, False]:
            for case in sorted(CASES, key=lambda x: (-x.h, x.switch_only)):
                if args.cases and case.name not in args.cases:
                    continue
                if args.build and full != (args.build == "Full"):
                    continue
                if not full and case.name in ("low_eta", "high_eta", "high_iq", "hot_switch", "switch_pad"):
                    continue
                watts = losses(case, full)
                assert {r.split(".")[0] for r in watts} <= fitted[full]
                row = reading(board, case, full, watts, args.output)
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=row, lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
                f.flush()


if __name__ == "__main__":
    main()
