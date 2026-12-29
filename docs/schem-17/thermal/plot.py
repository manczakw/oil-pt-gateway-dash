"""Draw the 80 °C comparison using the solver's front grid and junction readings."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BG, WHITE, MUTED, MINT = "#0e1b29", "#f7fbff", "#bdd0df", "#82e3cc"
COLORS = ["152646", "244e84", "286c95", "278f96", "5ab594", "b8ce79",
          "f2d164", "f9af49", "f68140", "ea4a38", "ca273b", "980f3f"]
PARTS = {"U1": (-133, 60), "U16": (116, 28), "U2": (-54, 100), "U13": (-36, 113)}


def colorize(values):
    scale = np.linspace(80, 135, len(COLORS))
    rgb = np.array([list(bytes.fromhex(c)) for c in COLORS]).T
    bins = np.stack([np.interp(np.nan_to_num(values), scale, x) for x in rgb], axis=-1)
    bins[np.isnan(values)] = [14, 27, 41]
    return Image.fromarray(bins.astype("uint8"))


def draw_board(field, data):
    im = colorize(field).resize((700, 520), Image.Resampling.BILINEAR)
    x0, y0 = data["bounds"][:2]
    d = ImageDraw.Draw(im, "RGBA")
    for polygons in data["pads"].values():
        for points in polygons:
            p = [(round(10*(x-x0)), round(10*(y-y0))) for x, y in points]
            d.polygon(p, outline=(249, 253, 255, 62))
    for x, y, diameter in data["holes"]:
        cx, cy = 10*(x-x0), 10*(y-y0)
        r = 5*diameter
        d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(14, 27, 41, 214))
    return im


def render(data, run, file):
    with (run/"results.csv").open() as f:
        rows = {(r["case"], r["build"]): r for r in csv.DictReader(f)}
    im = Image.new("RGB", (1520, 1596), BG)
    draw = ImageDraw.Draw(im)

    def label(x, y, text, size, color=WHITE, bold=False, anchor="lm"):
        font = ImageFont.truetype("DejaVuSans"+("-Bold" if bold else "")+".ttf", size)
        draw.text((x, y), text, font=font, anchor=anchor, fill=color)

    label(44, 44, "SCHEM-17    /    OIL PRESSURE GATEWAY", 20, MINT, True)
    label(44, 100, "Heat at 80 °C local ambient", 43, WHITE, True)
    label(44, 153, "16 V after D2     ·     30.7 mA analog     ·     62 mA digital when fitted", 22, MUTED)
    label(912, 41, "Front copper and laminate   /   °C", 20, MUTED)
    im.paste(colorize(np.linspace(80, 135, 560)[None, :]).resize((560, 22)), (912, 67))
    for t in (80, 90, 100, 110, 120, 130, 135):
        label(912 + (t-80)*560/55, 111, str(t), 18, WHITE, False, "mm")
    label(912, 153, "Labels show estimated junction temperatures", 20, MUTED)
    draw.line((44, 194, 1476, 194), "#345368", 2)
    for i, (case, title, caption) in enumerate([
        ("hot", "Reference case", "10 W/m²K per face    ·    70% buck efficiency    ·    U2 ground current 2 mA"),
        ("adverse", "Weak cooling and higher losses", "5 W/m²K per face    ·    55% buck efficiency    ·    U2 ground current 5 mA")
    ]):
        y = 321+650*i
        label(44, y-85, title, 28, WHITE, True)
        label(1476, y-85, caption, 20, MUTED, False, "rm")
        for build, x, name in (("Full", 44, "Full"), ("AnalogOnly", 776, "Analog only")):
            row = rows[case, build]
            label(x, y-32, name, 23, MINT, True)
            label(x+700, y-32, f'{float(row["board_W"]):.3f} W on board', 19, MUTED, False, "rm")
            front = np.load(run/f"{case}-{build}.npy")
            im.paste(draw_board(front, data), (x, y))
            for ref, (dx, dy) in PARTS.items():
                if not row[ref+"_Tj_C"]:
                    continue
                temp = float(row[ref+"_Tj_C"])
                a, b = data["positions"][ref]
                px = x+round((a-data["bounds"][0])*10)
                py = y+round((b-data["bounds"][1])*10)
                cx, cy = px+dx, py+dy
                draw.line((px, py, cx, cy), BG, 5)
                draw.line((px, py, cx, cy), WHITE, 2)
                draw.ellipse((px-6, py-6, px+6, py+6), fill=BG, outline=WHITE, width=2)
                alert = temp > 125
                edge = "#ffb08d" if alert else WHITE
                draw.rounded_rectangle((cx-82, cy-21, cx+82, cy+21), radius=7,
                                       fill=BG, outline=edge, width=2)
                label(cx, cy-1, f"{ref}  {temp:.1f}°", 20, edge, True, "mm")
    label(44, 1530, "U1   5 V analog LDO        U2   3.3 V LDO        U16   digital buck        U13   2.5 V reference", 22, WHITE, True)
    label(44, 1569, "Peach labels exceed 125 °C. Allow another 5 °C for design margin. Steady-state estimates only.", 21, MUTED)
    im.save(file)


if __name__ == "__main__":
    render(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]), sys.argv[3])
