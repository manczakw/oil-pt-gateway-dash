"""Exercise the CLI in isolated directories, never against a board's calibration."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / "tools/calibrate.py"
UNITY = {
    "vdda_mv": 3276, "pressure_mv": 2500, "in0": 1562.5,
    "excitation_mv": 5000, "in6": 2500, "bias_mv": 2500, "pullup_ohm": 4700,
}


class CalibrationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.tool = self.directory / "tools/calibrate.py"
        self.tool.parent.mkdir()
        shutil.copyfile(TOOL, self.tool)
        self.header = self.directory / "build/calibration.h"

    def cli(self, *args, **changes):
        inputs = {**UNITY, **changes}
        flags = [f"--{name.replace('_', '-')}={value}"
                 for name, value in inputs.items() if value is not None]
        return subprocess.run([sys.executable, self.tool, *flags, *args], cwd=self.directory,
                              capture_output=True, text=True, timeout=5)

    def generate(self, **changes):
        result = self.cli(**changes)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.header.read_text()
        self.assertIn("static const Calibration calibration = {", text)
        self.assertTrue(text.endswith("};\n"))
        self.assertNotIn("#error", text)
        return {key: int(value) for key, value in re.findall(r"\.(\w+) = (\d+),", text)}

    def test_nominal_and_measured(self):
        self.assertEqual(self.generate(), {
            "pressure_gain": 10000, "excitation_gain": 10000, "bias_mv": 2500,
            "pullup_ohm": 4700, "feed_uv": 0, "return_uv": 0, "pressure_uv": 0,
            "ntc_lead_deciohm": 0,
        })
        harness = dict(bias_mv=2450, pullup_ohm=4800, feed_uv=20000,
                       return_uv=10000, pressure_uv=5000, ntc_lead_deciohm=10)
        # Fractional instruments and means give 10046.505... and 9950.389...
        measured = self.generate(vdda_mv=3276.2, pressure_mv=2500.125, in0=1555.25,
                                 excitation_mv=5000.625, in6=2512.625, **harness)
        self.assertEqual(measured, dict(pressure_gain=10047, excitation_gain=9950, **harness))

    def test_gain_edges_and_rounding(self):
        # With this fixture each mV adds 4 and 2 gain units, respectively.
        gains = self.generate(pressure_mv=2450, excitation_mv=5100)
        self.assertEqual((gains["pressure_gain"], gains["excitation_gain"]), (9800, 10200))
        gains = self.generate(pressure_mv=2500.125, excitation_mv=5000.25)
        self.assertEqual((gains["pressure_gain"], gains["excitation_gain"]), (10001, 10001))

    def test_bad_inputs_invalidate_an_existing_header(self):
        self.generate()
        with self.header.open() as previous:
            for name, value, reason in [
                ("in0", None, "--in0"), ("in0", "nan", "--in0"),
                ("in0", 0, "--in0"), ("in6", 4095, "--in6"),
                ("in6", "inf", "--in6"), ("vdda_mv", 2999.9, "--vdda-mv"),
                ("pressure_mv", 1499, "--pressure-mv"), ("excitation_mv", 5251, "--excitation-mv"),
                ("pressure_mv", 2449.75, "pressure gain 9799"),
                ("excitation_mv", 5100.5, "excitation gain 10201"),
                ("bias_mv", 2551, "--bias-mv"), ("pullup_ohm", "4700.2", "--pullup-ohm"),
                ("feed_uv", -1, "--feed-uv"), ("return_uv", 20001, "--return-uv"),
                ("pressure_uv", 5001, "--pressure-uv"), ("ntc_lead_deciohm", 11, "--ntc-lead-deciohm"),
            ]:
                with self.subTest(name=name, value=value):
                    result = self.cli(**{name: value})
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(reason, result.stderr)
                    self.assertIn("#error", self.header.read_text())
                    self.assertNotIn("static const", self.header.read_text())
            # Atomic replacement keeps the old inode intact for existing readers.
            self.assertIn("static const", previous.read())
        self.generate()
        result = self.cli(feed_uv=15001, return_uv=15000)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("30000", result.stderr)
        self.assertIn("#error", self.header.read_text())
        self.assertEqual(list(self.header.parent.iterdir()), [self.header])

    def test_help_and_output_path(self):
        self.generate()
        before = self.header.stat()
        self.assertEqual(self.cli("--help").returncode, 0)
        self.assertEqual(self.header.stat().st_ino, before.st_ino)
        other = self.directory / "notes"
        other.write_text("untouched")
        self.assertNotEqual(self.cli("--output", str(other)).returncode, 0)
        self.assertIn("#error", self.header.read_text())
        self.header.unlink()
        self.header.symlink_to(other)
        self.assertNotEqual(self.cli().returncode, 0)
        self.assertTrue(self.header.is_symlink())
        self.assertEqual(other.read_text(), "untouched")
        self.header.unlink()
        self.header.write_text("personal settings")
        self.assertNotEqual(self.cli().returncode, 0)
        self.assertEqual(self.header.read_text(), "personal settings")

    def test_symlinked_build_directory(self):
        self.header.parent.symlink_to(self.directory, target_is_directory=True)
        self.assertNotEqual(self.cli().returncode, 0)
        self.assertFalse((self.directory / "calibration.h").exists())


if __name__ == "__main__":
    unittest.main()
