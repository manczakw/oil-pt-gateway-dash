"""Verify clean Linux builds offline after make deps. No hardware targets."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("Makefile", "src/*.[ch]", "sim/*.[ch]")
BUILD = ("src/startup.S", "stm32g031g8.ld", "tools/*.py", "build/cmsis/*.h",
         "build/cmsis/*-LICENSE.*", "sim/*.js", "sim/index.html", "sim/style.css", "sim/package.py")
CHECKS = ("tests/*.py", "tests/*.js", "tests/test_*.c", "*.md")
OUTPUTS = ("bench.bin", "corners.bin", "dashboard.bin", "dashboard-edge.bin", "simulator.wasm", "simulator.html")
SANITIZERS = "-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie"


def stage(dest, patterns):
    # No existing objects, executables or user calibration profile.
    for pattern in patterns:
        for source in ROOT.glob(pattern):
            target = dest / source.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)


def verify(work):
    env = os.environ.copy()
    # Retain explicit tool paths but isolate child makes from parent options,
    # the jobserver and injected targets. Keep smoke-test assertions enabled.
    for key in ("MAKEFLAGS", "GNUMAKEFLAGS", "MFLAGS", "MAKEOVERRIDES", "MAKEFILES", "PYTHONOPTIMIZE"):
        env.pop(key, None)
    env["OIL_LINK_OFFLINE"] = "1"
    first, second, sanitized = work / "first", work / "second", work / "sanitized"
    stage(first, SOURCES + BUILD + CHECKS)
    stage(second, SOURCES + BUILD)
    stage(sanitized, SOURCES + ("tests/test_*.c",))

    print("Checking nominal firmware, simulator, studies and Arm execution", flush=True)
    checks = ["check", "check-sim", "studies", "smoke", "check-spi"]
    subprocess.run(["make", "-s", *checks], cwd=first, env=env, check=True)
    print("Rebuilding firmware and simulator from clean sources", flush=True)
    subprocess.run(["make", "-s", "all", "dashboard-edge", "simulator"], cwd=second, env=env, check=True)
    for name in OUTPUTS:
        data = (first / "build" / name).read_bytes()
        if not data or data != (second / "build" / name).read_bytes():
            raise SystemExit(f"Empty or non-reproducible output {name}")
    print("Byte-for-byte matches for " + ", ".join(OUTPUTS), flush=True)

    tests = sorted("build/" + path.stem for path in (sanitized / "tests").glob("test_*.c"))
    if not tests:
        raise SystemExit("No native C tests found")
    print(f"Checking {len(tests)} native C tests with ASan and UBSan", flush=True)
    env["HOSTCC"] = env.get("HOSTCC", "cc") + " " + SANITIZERS
    # LeakSanitizer cannot run under ptrace. Keep address checks enabled.
    env.setdefault("ASAN_OPTIONS", "detect_leaks=0")
    subprocess.run(["make", "-s", *tests], cwd=sanitized, env=env, check=True)
    for test in tests:
        subprocess.run([test], cwd=sanitized, env=env, check=True)


if __name__ == "__main__":
    try:
        with tempfile.TemporaryDirectory(prefix="oil-verify-") as directory:
            verify(Path(directory))
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Verification failed. {error}") from None
    print("Offline verification passed")
