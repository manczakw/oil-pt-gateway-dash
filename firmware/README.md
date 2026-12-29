# OIL LINK · FULL bench firmware v0.8.1

**29 December 2026 · STM32G031G8U3 · SCHEM-18 Bench Rev J · rev.1.0.1**

[OLED simulator](sim/README.md) · [Work plan and KiCad review](PLAN.md) · [Pin map and electrical notes](firmware.md) · [Bench procedure](../pcb/docs/bench-checks.md)

**The only firmware target is U4 on the FULL board.** Use the FORBOT
Nucleo's ST-LINK only as an external SWD probe. Follow the
[Linux programming guide](ST-LINK.md) for J4 wiring, flashing and debugging.

**On the assembled FULL board, start with `build/bench.elf` and the OLED and sensor disconnected.**
No firmware has run on the physical board. U4 observes pressure, temperature,
excitation and the protected input. The analog watchdog alone commands
the isolated switch. A plausible wrong signal can fool both paths. No
image measures contact state or branch current. FALLBACK has no MCU.

## How the firmware works

On reset, the [dashboard](src/main.c) starts the MCU watchdog, calibrates
the ADC and gives the analog inputs 50 ms to settle before starting the
OLED. Every **20 ms** it [reads five channels](src/board.c) four times
while SPI is idle. The diagram shows nominal values and bench thresholds.

[![Dashboard loop from ADC samples through pressure and temperature conversion to live readings, warnings and OLED updates](dashboard-flow.svg)](dashboard-flow.svg)

The [conversion code](src/measure.c) pairs each pressure sample with its
own supply reading. For example, 2.40 V at 4.80 V and 2.60 V at 5.20 V
both represent 5.0 bar. Temperature uses a separate 2.5 V bias and the
[Bosch NTC curve](firmware.md#temperature-curve).

The [warning checks](src/monitor.c) use the lowest pressure and highest
temperature in each [scan](src/burst.c) before smoothing. If pressure
reads 2.1, 2.1, 1.7 and 2.1 bar, the average is 2.0 bar. The display
shows **1.7 bar and LOW** because the third reading crossed the 1.80 bar
threshold. The [OLED refreshes](src/frame.h) immediately on a warning
change, flash transition or urgent reading.

| What goes wrong | What the firmware does |
|---|---|
| Invalid sensor reading | Show ERR and dashes for the affected value. Keep sampling. |
| OLED fault on PA8 or SPI timeout | Turn off the panel until reset. Keep updating [live diagnostics](#swd-observations). |
| ADC conversion fails or the warning decision misses the 20 ms deadline | Invalidate readings, turn off the panel and [stop feeding the MCU watchdog](POWER.md#abrupt-loss-and-controlled-shutdown). |

## Preview without hardware

Run `make simulator` from `firmware/` with Clang, LLD and Python 3, then
open `build/simulator.html` in a browser. The [offline player](sim/README.md)
uses the dashboard's C code and synthetic sensor inputs. Select **Combined
warnings** and **Jump to warning**, then play at 0.25×. Use **Manual** to
change the 5 V supply or disconnect a sensor. Use [Inspect](sim/README.md#inspect-a-scan)
to see the raw ADC codes and normalized readings. [Compare warning styles](sim/README.md#compare-warning-styles)
on the same scan. The default **Full flash** view matches the dashboard.

Select **Circuit** for nine [electrical tests](ELECTRICAL.md). Compare
the Rev J filters at a fixed 1.84 bar, then try **Ground offset** with
the oil at 120 °C. See the [pressure error budget](PRESSURE.md),
[NTC curve and pull-up study](NTC.md) and [PCB suggestions](PCB-SUGGESTIONS.md)
before considering hardware or calibration changes.

## Live dashboard

The dashboard shows the first qualified pressure and temperature readings
after electrical settling and calibration. There is no splash screen.
Both rows use **20-pixel digits** with a gap between the pressure bar
and temperature row. **Full flash** reverses the whole picture for
240 ms and restores it for 260 ms, repeating until the last eligible
warning clears. Readings keep updating in both phases. Review the
[BGB evidence and validation plan](WARNINGS.md) before interpreting the
provisional thresholds.

| Label | Appears when | Clears when |
|---|---|---|
| LOW | Pressure ≤1.80 bar | ≥2.00 bar for 500 ms |
| HOT | Oil temperature ≥115 °C | ≤110 °C for 500 ms |
| ERR | The affected reading is invalid, shown as dashes | 400 ms valid, with a [warning exception](WARNINGS.md#display-behavior) |

The [response tests](RELIABILITY.md) cover noise, dropouts and supply
changes. The [power checks](POWER.md)
cover initialization, crank disturbances, loss of a peripheral,
interrupted updates and restarts with retained SRAM.

A valid zero at key-on shows a steady LOW. A subsequent loss of pressure
can trigger the pulse once pressure has been established. U4 has no RPM
signal. No label establishes engine health or switch state.

## Build and test

Use GNU Make, Python 3, a host C11 compiler and Arm GNU bare-metal GCC with
binutils and libgcc. Debian packages are `make`, `python3`, `gcc`,
`gcc-arm-none-eabi` and `binutils-arm-none-eabi`. Run from `firmware/`.

```sh
make test          # Host checks only, no network or Arm tools
make               # Default first-flash build
make check         # Tests and the three standard images
make smoke         # Optional Arm instruction tests, needs Python Unicorn 2.1
make studies       # Recalculate pressure and NTC tables with Python and host C
make check-sim     # Desktop checks, needs Clang, LLD and Node.js 18+
make check-spi     # Replay all circuit cases through both dashboards
make verify        # All checks, clean rebuild comparison and native sanitizers
```

See [pre-board verification](VERIFICATION.md) for all dependencies, offline
operation and results. The full suite uses temporary builds and leaves any
local calibration untouched. No USB device is needed.

The first target build [downloads and verifies](tools/cmsis.py) seven
headers and both licenses from [ST CMSIS Device G0 v1.4.5](https://github.com/STMicroelectronics/cmsis-device-g0/tree/f576c24e123edf3332988ecd49512c0f35f85186)
and [Arm CMSIS 5.9.0](https://github.com/ARM-software/CMSIS_5/tree/2b7495b8535bdcb306dac29b9ded4cfb679d7e5c).
Both use Apache 2.0. To prepare an offline build, run `make deps` online
and retain `build/cmsis/`. SHA-256 checks also apply to cached inputs.
Use `make CROSS=/path/to/arm-none-eabi-` for a compiler outside PATH.
No target uses a bootloader, RTOS, persistent settings or data logging.

| Build | Image in `build/` | What it does after reset | Flash / static RAM in bytes |
|---|---|---|---:|
| `make bench` | `bench.elf` | Holds PC6 and all OLED signals low, disables U10, updates live SWD values | 5,412 / 208 |
| `make corners` | `corners.elf` | Clears all display RAM, starts dim and draws four static corner marks | 6,384 / 1,232 |
| `make dashboard-edge` | `dashboard-edge.elf` | Optional lower-coverage edge and badge pulses for supply checks | 8,252 / 1,232 |
| `make dashboard` | `dashboard.elf` | Live bar and °C readings with repeating full-screen LOW, HOT and ERR pulses | 8,196 / 1,232 |

Sizes come from Arm GNU GCC 14.2.1 with `-Os`. The [linker](stm32g031g8.ld)
checks 64 KiB flash and 8 KiB SRAM with at least 2 KiB remaining for stack.
Each build produces a map and a [vector-checked](tools/check_image.py)
raw `.bin` alongside the ELF. Nothing is flashed automatically.

## Board calibration

The normal builds use nominal components and zero harness compensation.
The [calibration procedure](CALIBRATION.md) covers the separate
`calibrated-bench` and `calibrated-dashboard` builds after metering the
board. The calibrated dashboard also uses full flash. Both calibrated
images require a local measured profile. Check `*bench.cal` in GDB.
All builds use the same conversion code and warning thresholds. There are no measured
settings for this board yet.

## First board

1. Follow the [analog and supply sequence](../pcb/docs/bench-checks.md#full-supply-and-adc-checks)
   using a current-limited fixture and isolated receiver simulator. Complete
   the R16-open buck and dummy-load checks first. Change links with power
   off. Keep J2.1 isolated from board ground. Never use a vehicle for bring-up.
2. Follow [J4 orientation and SWD wiring](firmware.md#first-flash). Pin 1
   is VTref only. Connect under reset with NRST, program and verify the
   bench ELF, or use its BIN at `0x08000000`. Leave option bytes unchanged.
   Cold-boot without the probe. Expect one roughly 60 ms DBG blink. Verify
   PB4 stays low until the ADC pins are analog and that DBG is low thereafter.
3. Attach SWD for a separate run. Check `bench.scans` advances, compare
   `bench.latest.vdda_mv` with C21, and inspect PA1/PA8 before applying
   known simulator inputs. With 5.00 V excitation, J2.2 at 0.50, 2.50 and
   4.50 V should give 0.0, 5.0 and 10.0 bar. A fixed 2.50 V fault also
   reads 5.0 bar. Verify low-pressure opening with the MCU running and halted.
4. After the [unloaded and dummy-load OLED checks](../pcb/docs/bench-checks.md#full-supply-and-adc-checks),
   verify the [J3 crossover](../pcb/docs/wiring.md) and connect with power
   off. Run `corners` first. The longest horizontal mark belongs at top
   left. Check `dashboard-edge` under load before testing `dashboard`.
   Follow the [OLED measurement sequence](PCB-SUGGESTIONS.md#4-oled-current-limit).
   Keep contrast at `0x08` pending measurements. Never halt during a
   flash as the bright frame can persist indefinitely.

**Power caveat.** R52 enables U10 during reset even with the bench image.
Software can take control only once running. The [white Raystar specification](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=11)
gives 60 mA typical and 120 mA maximum at 3.0 V with half the pixels lit.
U10 is set to about 100 mA typical. Full flash can light [86.5% of the
panel](sim/README.md#compare-warning-styles) for 240 ms every half second. [PA8 can stay high under limiting](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=12).
The 3.3 V draw and safe brightness are unknown.

## SWD observations

Load the matching ELF symbols. Halt once acquisition is running. Inspect
the following expressions between scans, for example at the watchdog
reload in [main.c](src/main.c). A halt midway through copying a structure
can give a partially updated result.

```gdb
p/x bench.reset_csr
p/x bench.device_id
p bench.panel
p bench.stop_reason
p bench.failed_round
p bench.scans
p bench.missed_periods
p bench.version
p *bench.cal
p bench.raw
p bench.latest
p bench.view
p bench.pressure_min_cbar
p bench.pressure_max_cbar
p bench.temperature_min_decic
p bench.temperature_max_decic
p bench.acquisition_ms
p bench.frame_ms
```

Check `stop_reason == STOP_NONE` and that `scans` is advancing. A stopped
acquisition clears the raw codes and durations, invalidates the extrema
and both rows, disables U8, stops the display and withholds further
watchdog reloads. The last completed scan count stays visible until reset.
Halt at the wait loop in `acquisition_failed` to inspect these fields
before the next reset. There is no retained fault log.

| Stop reason | Meaning |
|---|---|
| `STOP_NONE` | No acquisition stop recorded. Also true before the first valid burst. |
| `STOP_WATCHDOG` | Watchdog configuration did not finish in time |
| `STOP_ADC_INIT` | ADC calibration or enable timed out |
| `STOP_ADC_ROUND` | A conversion failed or overran. `failed_round` is 1–4, otherwise zero. |
| `STOP_DEADLINE` | Acquisition through the warning decision took at least 20 ms |

The counter advances once per completed burst.
`raw` contains the last round's timestamp, five ADC codes and two fault
flags. `latest` holds the [four-round means](src/burst.c) and the union of
faults. The extrema cover this burst only. Pressure uses hundredths of a
bar and temperature uses tenths of a degree. Inspect `pressure_5v_mv`
and `ntc_deciohm` for meter checks. `view` contains the filtered digits,
labels, inversion state, urgent refresh request and temperature step flag.
Only the dashboard sends live readings to the panel. `panel` records
shutdown even if PA8 later returns high.

`acquisition_ms` covers the current burst through the warning decision.
`frame_ms` covers the most recent successful live redraw from its burst
start through SPI completion. Both use the 1 ms tick. A zero value can
mean that no tick boundary was crossed. Neither measures light output.

There is no RAM history, statistics window or nonvolatile log. The
[1,024-sample noise checks](../pcb/docs/bench-checks.md#full-supply-and-adc-checks)
still require separate bench acquisition. Check for missed periods, resets,
fixture changes and unexpected panel state. A debugger halt freezes the
watchdog and can leave old digits displayed indefinitely. Reset afterwards.

## Measurement and display

[Board setup](src/board.c) keeps HSI16, PA13/14 and NRST. The 12-bit ADC
uses PCLK/2 and 160.5 sampling cycles. Eight corrected calibration factors
are averaged before conversion, following [ST's calibration procedure](https://github.com/STMicroelectronics/stm32g0xx-hal-driver/blob/master/Src/stm32g0xx_hal_adc_ex.c#L131-L184).
Check actual VDDA during calibration and restart after major supply changes.
[ES0487 sections 2.5 and 2.12](https://www.st.com/resource/en/errata_sheet/dm00625293-stm32g031x4-x6-x8-device-errata-stmicroelectronics.pdf#page=10)
cover low-voltage offset, ADC configuration and SPI shutdown. Match the
silicon revision using the upper half of `bench.device_id`.

After PB4 rises, allow 50 ms for settling. Read IN0 and IN6 together,
then IN2, IN11 and internal IN13, in separate single conversions with
SPI idle. Repeat four times, with [LFTRIG enabled](firmware.md#measurements).
A missing conversion or a burst taking at least 20 ms through the warning
decision disables U8, blanks the panel and stops feeding the nominal
500 ms MCU watchdog. Each timely complete burst feeds it,
including invalid sensor readings. A stalled processor may leave the
previous display visible until reset. Timeouts and settling intervals
are provisional.

[Conversion](src/measure.c) uses integer arithmetic and the [Bosch PST-F 1
table, page 2](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=2).
[Normalize pressure](firmware.md#pressure-normalization) using paired IN0
and IN6 readings. At 5 bar, 2.40 V at 4.80 V excitation and 2.60 V at
5.20 V excitation both give about 2,500 mV on the 5 V scale.
[Temperature](firmware.md#temperature-curve) uses VREFINT, R4 and U13
independently of IN6. Use a local beta approximation between the Bosch
points. Calibrate the nominal 4,700 Ω and 2,500 mV against the assembled board.
Allow one ADC count at zero pressure and 1.5 counts at full pressure
for rounding in the paired inputs and gain correction. Allow one at the
hot NTC endpoint and two at the cold end for IN2 and VREFINT rounding.
Real sensor offsets may trigger this narrow bench check near either limit.

[Fault bits](src/measure.h) accompany every result. Frames older than
250 ms, invalid references, or a low PA1 suppress both oil values. PA1 is
checked at the scan boundaries and sampled at 1 ms ticks. After settling,
a low tick is remembered through the next scan. The reference check
accepts factory codes 1500–1800 and estimated VDDA 3,000–3,600 mV.
A missing excitation or a value outside 4,750–5,250 mV at J2.3 or the
estimated sensor supply suppresses pressure. NTC uses a separate bias.
A low PA8 flags the display without discarding sensor data. Check VREFINT and J2.3 against
a meter. These bounds cannot prove voltage at the far end of the cable.

[Rendering](src/screen.c) uses eight 128-byte pages. It keeps the
[enclosure preview](../enclosure/oled_preview.py) icons, units and
illustrative bar scales of 0–6 bar and 20–150 °C. Numbers cover 0.0–10.0 bar and −40–150 °C. Two dashes and
an empty bar indicate an unavailable value. The bars have no warning
threshold or relationship to the isolated contact.

[Display code](src/display.c) holds reset low during initialization, raises CS
before PC6, waits another 10 ms and uses transmit-only SPI1 at 1 MHz.
It clears all [132 controller columns](https://www.digole.com/products_pictures/YWRtaW4%3D/72/CH1116%20%20V0_2.pdf#page=20)
before display-on. The 128 visible columns start at offset 4 per
[Raystar section 6.2](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=12).
Contrast `0x08` is a bench starting point. The dashboard refreshes at
10 Hz, on label or polarity changes and on [urgent readings](WARNINGS.md#display-behavior). PA8 lows observed at
1 ms ticks or during transfers are latched. Shorter pulses can escape detection.
A detected display fault or SPI timeout shuts off the panel until reset.
Acquisition continues. The write-only panel cannot confirm what is visible.

## Evidence and limits

Host tests cover the transfer functions, fault handling, timer wrap,
supply variation, filtering, warning timing and screen pixels.
[Optional CPU tests](tests/smoke.py) execute the linked images using a
Cortex-M0 instruction model with synthetic register responses. They check
ADC order, PA6, watchdog writes, a step in both supply voltages, warning
frames, recovery, panel faults and timeouts. The tests do not model STM32
peripheral timing, watchdog expiry, rail behavior, calibration accuracy
or actual glass.
See the [remaining bench work](PLAN.md#work-sequence-and-acceptance).
