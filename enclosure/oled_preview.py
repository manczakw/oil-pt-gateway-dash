"""Replay the illustrative oil trace through the firmware's FULL dashboard.

A native build of the simulator provides the actual CH1116 display pages.
The shared example was 3.4 bar and 98 °C. Only the inputs are illustrative.
"""
import argparse
import csv
import ctypes
from itertools import pairwise
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageSequence

FIRMWARE = Path(__file__).resolve().parent.parent / "firmware"
SAMPLE_MS = 100

# Deciseconds, tenths of a bar, whole °C. Compress the sensor events into
# five seconds while keeping the dashboard filters and 2 Hz warning in real time.
STAGES = {
    "cold start": [(0, 0, 20), (2, 0, 20), (3, 24, 20), (5, 54, 20)],
    "warm-up": [(6, 52, 28), (10, 48, 60), (14, 37, 90), (16, 34, 99)],
    "driving": [(17, 34, 99), (21, 47, 99), (24, 34, 99), (26, 34, 98),
                (32, 34, 98), (34, 26, 98)],
    "idle": [(35, 18, 98), (38, 12, 98), (42, 11, 98)],
    "shutdown": [(43, 11, 98), (45, 6, 98), (46, 0, 98), (49, 0, 98)],
}


def samples():
    anchors = [(t, p, c, name) for name, points in STAGES.items() for t, p, c in points]
    for (t, p, c, name), (t1, p1, c1, _) in pairwise(anchors):
        for tick in range(t, t1):
            fraction = (tick - t) / (t1 - t)
            yield tick, round(p + fraction * (p1 - p)), round(c + fraction * (c1 - c)), name
    yield anchors[-1]


def dashboard(inputs, firmware):
    """Run every scan, including those between 100 ms input samples."""
    with TemporaryDirectory() as work:
        lib = Path(work) / "dashboard.so"
        subprocess.run(["cc", "-std=c11", "-O2", "-fPIC", "-shared", "-Isrc",
                        "sim/core.c", "src/measure.c", "src/burst.c", "src/monitor.c",
                        "src/screen.c", "-o", str(lib)], cwd=firmware, check=True)
        sim = ctypes.CDLL(str(lib))
        sim.sim_step.argtypes = [ctypes.c_int] * 4
        sim.sim_step.restype = sim.sim_reset.restype = None
        sim.sim_pixels.restype = ctypes.POINTER(ctypes.c_ubyte)
        sim.sim_reset()
        scan = sim.sim_scan_ms()
        assert SAMPLE_MS % scan == 0 and scan % 10 == 0
        for _, tenths, degrees, _ in inputs:
            for _ in range(SAMPLE_MS // scan):
                sim.sim_step(tenths * 10, degrees * 10, 5000, 0)
                yield bytes(sim.sim_pixels()[:1024]), scan


def bitmap(pages):
    """Unpack the controller's eight pages, least significant bit at the top."""
    pixels = bytes(255 if b & (1 << bit) else 0
                   for page in range(0, 1024, 128)
                   for bit in range(8)
                   for b in pages[page:page+128])
    return Image.frombytes("L", (128, 64), pixels).convert("1")


def frames(scans):
    """Coalesce identical scans without rounding the warning transitions."""
    images, durations = [], []
    previous = None
    for pages, ms in scans:
        if pages != previous:
            images.append(bitmap(pages))
            durations.append(0)
            previous = pages
        durations[-1] += ms
    return images, durations


def save_gif(target, scans, scale):
    images, durations = frames(scans)
    size = (128 * scale, 64 * scale)
    enlarged = [f.resize(size, Image.Resampling.NEAREST) for f in images]
    enlarged[0].save(target, save_all=True, append_images=enlarged[1:],
                     duration=durations, loop=0, disposal=1)
    with Image.open(target) as animation:
        assert animation.n_frames == len(images)
        for i, frame in enumerate(ImageSequence.Iterator(animation)):
            assert frame.info["duration"] == durations[i]
            pixels = frame.convert("1").resize((128, 64), Image.Resampling.NEAREST)
            assert pixels.tobytes() == images[i].tobytes(), (target, i)


def export(directory, firmware=FIRMWARE):
    inputs = list(samples())
    scans = list(dashboard(inputs, firmware))
    directory.mkdir(exist_ok=True, parents=True)
    with (directory / "oled-samples.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["preview_s", "bar", "deg_C", "stage"])
        for tick, p, c, stage in inputs:
            writer.writerow([f"{tick / 10:.1f}", f"{p / 10:.1f}", c, stage])
    save_gif(directory / "oled-128x64.gif", scans, 1)
    save_gif(directory / "oled-preview.gif", scans, 4)
    # Cut after replay so the warning stays armed in the short clip.
    clip_scans = 2000 // scans[0][1]
    save_gif(directory / "oled-low.gif", scans[-clip_scans:], 4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--firmware", type=Path, default=FIRMWARE)
    args = parser.parse_args()
    export(args.directory, args.firmware)
