# OIL LINK v0.8.1 · pre-board verification

**29 December 2026 · FULL Rev J · STM32G031G8U3**

The [Linux runner](tools/verify.py) tests nominal firmware and a temporary
synthetic calibration. The only hardware target is U4 on FULL. There is
no USB, debug probe, physical sensor, vehicle or OLED in these checks.

## Reproduce

Run from `firmware/`. Use the [build requirements](README.md#build-and-test)
plus Clang with wasm32, matching LLD, Node.js 18+, Python Unicorn 2.1
and a host compiler with AddressSanitizer and UndefinedBehaviorSanitizer.
The reference run used GCC 14.2.0, Arm GNU 14.2.1, Clang and LLD 19.1.7,
Python 3.13.5, Unicorn 2.1.0 and Node.js 24.24.0 on Linux.

```sh
make deps                       # Populate and check the pinned CMSIS cache
make verify                     # Complete suite in fresh temporary directories
OIL_LINK_OFFLINE=1 make verify  # Require the cache even on the first step
```

By default the initial dependency step can fetch missing CMSIS files.
After that step downloads are disabled. The runner stages source files,
test fixtures, Markdown tables and verified CMSIS headers and licenses.
It does not copy an existing calibration, binaries or local test outputs.
The temporary calibrated profile is created only inside the emulation
test. Temporary files are discarded on exit. Use `make all dashboard-edge simulator`
separately to populate your own `build/` outputs. No flash action is part
of either command.

| Check | What must pass |
|---|---|
| `make check` | Native C and Python profile tests, three standard Arm builds, memory limits and vector checks |
| `make check-sim` | Offline player, warning timing, screen pixel checks, circuit traces and [step table](ELECTRICAL.md) |
| `make studies` | Reproduce the [NTC](NTC.md) and [pressure](PRESSURE.md) tables or fail on disagreement |
| `make smoke` | Linked Arm startup, reset, fault handling, watchdog writes and synthetic calibration |
| `make check-spi` | Compare both linked dashboards with the desktop player on each electrical test |
| Additional `verify` steps | Independently rebuild all four nominal BINs, Wasm and HTML, compare exact bytes and rerun all ten native C tests under ASan and UBSan |

Sanitizers run on the host. Leak detection defaults off for compatibility
with traced Linux processes. Clean builds compare executable images and
the bundled simulator. ELF debug paths and map files are excluded.
A different compiler version can produce different code.

## Endurance and warnings

The [fixed-seed test](tests/test_endurance.c) starts from 0x03108000.
It exercises 1,048,576 scans, 4,194,304 samples, 256 monitor starts, 256
32-bit tick wraps and 7,396 injected 60 ms gaps. A second monitor runs
on a linear clock and must agree on every scan. The test checks the
validity of the burst against individual conversions, covers all nine
measurement fault bits and checks badge pixels in the held frame.
It rendered 264,463 frames in the reference run.

In **4,096** deliberate cases one of the four rounds crosses both LOW
and HOT while both means remain on the normal side. Every case must
show both badges and the urgent digits in the same frame. Replacing
the extrema with the averages in a temporary build failed this check.
These synthetic cases exercise the rules. Their frequencies do not
predict behavior in a car.

The [monitor tests](tests/test_monitor.c) check all 120 pulse starts
during a 60 s warning, including a run across tick wrap. They check a
second warning joining the first, the last warning clearing during
inversion, electrical faults at startup and a return to steady key-on LOW.
[Pixel tests](tests/test_large.c) cover all 203 × 383 row combinations.
They verify that every full pulse complements the complete outlined
frame. The old divider is absent. [Preview tests](tests/test_sim.js)
step through 2,658 scans and seek across the recurring pulse boundaries.

## Startup, acquisition and display

The [49 linked-image runs](POWER.md) include six deliberately interrupted
sequences and five new initialization or ADC fault injections. A failed
acquisition used to leave old raw codes and extrema available over SWD
alongside invalid oil readings. The [stop path](src/main.c) now invalidates
all those fields, clears the durations and reports a reason and round
until reset. Check [the debugger fields](README.md#swd-observations)
before treating a scan as current. A failed burst never increments the
completed count or causes a new watchdog reload.

The [SPI comparison](tests/spi_cases.js) sends the same synthetic ADC
codes to [the simulator](sim/core.c) and the [Arm instruction model](tests/smoke.py)
running each actual linked dashboard. Per image, the nine Rev J cases
passed across 1,809 scans and 36,180 channel conversions. Fault flags
and high-resolution readings agreed at every publication. The 401 live
frames (102 pulse, 299 steady) agreed on redraw scan, page addressing
and all 410,624 bytes. For a moving value without an identical steady
frame, the test removes the measured badge and border mask from the
edge version to check the full inversion. Startup blanking is checked
separately. Deliberately changing one pixel, a redraw scan or a
temperature between redraws in temporary comparison fixtures caused
the checks to fail.

Shared logic can have shared defects. This comparison checks the software
integration. It cannot verify the sensor model, execution timing, analog
trip, OLED supply, physical pixel orientation or light output. Keep
the [isolated bench checks](../pcb/docs/bench-checks.md) and
[first flash procedure](firmware.md#first-flash) open for v0.9.0.
No data logging, vehicle approval or production release.
