# FULL firmware work plan

**29 December 2026 · SCHEM-18 Bench Rev J · OIL LINK rev.1.0.1**

Build a bench instrument for U4 (STM32G031G8U3, UFQFPN28). Display Bosch
PST-F 1 pressure and temperature with explicit invalid states. Keep the
analog decision independent even with U4 reset, halted or absent. FALLBACK
has no U4. No firmware can confirm contact closure, U15 current, actual
sensor-end voltage or a plausible stuck pressure signal.

## What the repository establishes

Review baseline `a881626` has 214 tracked files. Generated production
files, KiCad recovery history, editor state and local caches are outside
the source inventory. The review covered these groups by purpose.

| Group | Files | What affects the firmware |
|---|---:|---|
| Root | 5 | Revision, scope, isolation, Apache 2.0 and checkout conventions |
| [Engineering history](../docs/README.md) | 74 | Older handoffs, part records, scripts, quotes and simulations explain faults. Discard old PA1 temperature and PA8 switch assignments. |
| [Enclosure](../enclosure/README.md) | 22 | Models, prints and renders define the viewing orientation. Use the [preview](../enclosure/oled_preview.py) for the layout only. Its animation and bar limits are illustrative. |
| [Hardware](../pcb/README.md) | 111 | Live project, six sheets, board, local libraries and rules define connections. Assembly maps, supplier snapshots, calculations, checks and fixtures identify fitted parts and remaining tests. |
| Firmware | 2 | [Startup notes](firmware.md) and a placeholder README. No prior executable, bootloader or toolchain in the tree. |

Opened [OIL-LINK](../pcb/OIL-LINK.kicad_pro) through KiCad 10.0.8 CLI.
Inspected the six-page export, live XML connections and routed pads.
ERC, saved and refilled DRC with parity, [schematic and layout checks](../pcb/tools/README.md)
passed. 110 nets, 465 pin assignments, 168 FULL and 98 FALLBACK placements.
These checks do not measure electrical performance.

### U4 connections

| Pads | Functions and paths |
|---|---|
| 3, 4 | +3V3 after R16, ground. VDD also supplies VDDA and VREF+. Leave VREFBUF off. |
| 6, 8, 12, 27 | PA0/IN0 pressure × 0.5, PA2/IN2 NTC, PA6/IN6 excitation × 0.4, PB7/IN11 protected input ÷ 11 before F2. U8 passes all four through R17/R25/R55/R60. |
| 24, 25 | PB4 enables U8 via R59. PB5 lights D30 through R122. Start both low. |
| 7, 16 | PA1 via R23 reads U3 fault. PA8 via R43 reads U10 fault. Both active low with external pulls. Neither proves healthy power. |
| 9, 10, 11, 13, 15, 17 | PA3 enables U10 via R28. R52 enables it during reset. J3.3–7 are PA4 CS, PA5 SCK, PA7 MOSI, PB1 D/C, PC6 reset. SPI1 AF0, transmit only. |
| 20, 21, 5 | PA13 SWDIO, PA14 SWCLK/BOOT0 and PF2 NRST to J4. Preserve reset, debug and option bytes. |
| 1, 2, 14, 18, 19, 22, 23, 26, 28 | NC. Leave unused pads alone. No external crystal or UART header. |

## Work sequence and acceptance

1. **Validate the board contract.** Compare [sheets 04](../pcb/04-mcu-and-adc.kicad_sch)
   and [05](../pcb/05-spi-oled.kicad_sch) with the board and both variants.
   Trace J2.2, J2.3 and J2.5 through the filters and switches. Preserve PA6
   as analog. Keep every ECU and watchdog net outside the software interface.
2. **Implement and test the measurement model on the host.** Use paired
   pressure and excitation, VREFINT calibration and the [Bosch table](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=2).
   Test 0/5/10 bar, thermistor endpoints, open and short, bad reference,
   missing excitation, fault polarity, stale data and timer wrap.
3. **Build the first SWD image.** Use freestanding C and Arm GNU tools,
   HSI16, no RTOS or flash writes. Start with the panel held off. Put the
   four inputs in analog mode without pulls before PB4 rises. Calibrate,
   settle and acquire 12-bit samples at 8 MHz with 160.5 sampling cycles.
   Keep SPI and DBG quiet during conversions. Provide timestamped raw
   data and diagnostics in RAM, bounded waits and a progress watchdog.
4. **Add opt-in OLED tests.** Start blank and dim. Check corner addressing
   before live values. Use the white Raystar CH1116, a 1 KiB page buffer
   and the [J3 crossover](../pcb/docs/wiring.md). Keep acquisition running
   on a display fault. Validate host rendering, link sizes and vectors for
   each image. The [white panel current](../pcb/order/rev-j.md#bench-limits)
   can exceed U10's typical setting.
5. **Validate on an isolated bench.** Follow the [supply checks](../pcb/docs/bench-checks.md#full-supply-and-adc-checks)
   and [first flash sequence](firmware.md#first-flash). Measure bias,
   ramp, ADC settling, noise over 1,024 samples per mode, panel current,
   orientation, watchdog reset and recovery. Verify a low-pressure trip
   with firmware halted using the isolated receiver. Stop on rail droop,
   repeated resets, current limiting or unexpected contact activity.

Stages 1–4 can be checked in software. Stage 5 requires hardware.
Keep only live values and runtime state. Data logging and persistent
settings are outside the current scope. Vehicle use remains unverified.

## Initial software baseline on 29 December 2026

Stages 1–4 have passed the software checks. The [build guide](README.md)
covers the three linked images and their limits. Arm GNU 14.2.1 produced
byte-identical BINs in two separate build directories. Host tests included
25,149 pressure combinations, all 20 Bosch NTC points and a sweep of both
temperature endpoints from 3,000 to 3,600 mV in 1 mV steps. The cold
endpoint required a two-count allowance for ADC and VREFINT rounding.
The screen matched the 260 logical frames of the enclosure preview.

Nine CPU emulation cases passed with synthetic peripheral responses. They
cover the three nominal boots, a fault present at startup, loss of a valid
sensor between refreshes, PA8 low during transfer or briefly at startup,
missing SPI TXE and missing ADC EOC. Stage 5 remains open. No target has
been programmed and no bench measurements were taken.

## Linux and ST-LINK · 29 December 2026

The owner will use the FORBOT Nucleo solely as the [external ST-LINK
programmer](ST-LINK.md) on Linux. All firmware runs on OIL LINK U4.
The PCB has not yet been ordered. After assembly and the supply checks,
connect through J4, identify U4 and flash the bench image. Take stage 5
measurements on the actual FULL board. Confirm the Nucleo board reference
before applying the MB1136 jumper and solder bridge instructions.

## v0.2.0 · 29 December 2026

The owner chose immediate data after electrical settling, visual warnings
that keep both readings visible and no logging. Removed the RAM history
and statistics window. Keep the latest scan and derived values accessible
over SWD. Use separate bench equipment for the hardware noise tests.

1. **Check the sensor paths.** Verified R54/R3 and R72/R73 against KiCad.
   Normalize the ratiometric output with the paired excitation code.
   Use U13, R4, VREFINT and the 20-point Bosch curve for the NTC.
   Expose equivalent millivolts at 5 V and tenths of an ohm for calibration.
2. **Filter the readout.** Start on the first qualified scan. Evaluate
   advisories before filtering. Show faults immediately, qualify recovery
   independently and remember PA1 lows sampled between scans.
3. **Implement and exercise warnings.** Use the [BGB evidence and limits](WARNINGS.md)
   for provisional thresholds. Pulse only the badges to preserve readings
   and limit the lit area. Keep the hardware pressure decision independent.

Host tests passed 249,249 pressure ratios and a separate 265,041-case
voltage sweep with independently quantized inputs. The latter used nine
pressures, 4.76–5.24 V excitation in 10 mV steps and 3.000–3.600 V VDDA
in 1 mV steps. Peak error was 2 mV on the equivalent 5 V output. All
nine pressure values rounded correctly to 0.01 bar. The 12,020 Bosch
table cases across that VDDA range gave at most 0.6 °C error. These are
ideal circuit calculations. They exclude component spread, ADC nonlinearity,
sensor tolerance, interpolation error between knots, leakage and wiring.

The three BINs matched a clean build byte for byte. Host checks passed
with AddressSanitizer and UndefinedBehaviorSanitizer. KiCad 10.0.8 ERC,
saved and refilled DRC with parity, netlist and layout checks passed.
Thirteen linked-image cases passed, including a step on both rails with
identical output frames, a single sampled PA1 low, recovery and simultaneous
LOW and HOT pulses. Stage 5 remains open until the PCB arrives. Compare
the [normalized output and NTC resistance](firmware.md#measurements) with
reference instruments before tuning thresholds, filtering or brightness.

## v0.3.0 · 29 December 2026

Focus on electrical accuracy with no logging, no automatic zeroing and
no change to the warning thresholds. The [calibration guide](CALIBRATION.md)
covers the optional measured builds and the limits of fixed compensation.

- **NTC model.** Preserve all 20 Bosch points. Across 448,060 distinct
  resistance values, maximum difference from a local beta calculation
  fell from 0.8066 °C for linear resistance interpolation to 0.0160 °C
  before rounding and 0.0659 °C after rounding to tenths. This is a model
  comparison. Across 12,020 quantized ADC and VREFINT cases at the Bosch
  points the peak error was 0.7 °C, up from 0.6 °C with the earlier curve.
- **Pressure.** Check the excitation band before rounding, both at J2.3
  and after modeled harness loss. The 3.3 V ratio sweep now accepts
  248,248 pairs. IN6 code 2606 estimates 5,250.18 mV and is rejected.
  The independent 265,041-case voltage sweep still gave 2 mV maximum
  error at the normalized output. The 16 divider corners, nine pressures,
  three excitation voltages and three ADC rails gave 1,296 checks, all
  correct to 0.01 bar with ideal gain calibration.
- **Synthetic harness.** The [fixture test](tests/test_calibration.c) assumes
  14 mV feed loss, 9 mV return lift, 1.2 mV pressure signal loss and a 0.6 Ω
  NTC lead. It combines four R4 and U13 corners, 61 ADC supply settings
  and eight temperatures. With those exact parameters known, the largest
  temperature error fell from 10.9 to 0.5 °C. These deliberately stressed
  values are test inputs only. No such profile ships in the default images.
- **Integration.** Five offline profile tests and 15 emulated image cases
  passed, including a temporary calibrated bench and dashboard. Clean
  rebuilds matched byte for byte. The host C tests also passed address
  and undefined behavior sanitizers. OpenOCD selected and verified the
  expected filenames against mock commands. KiCad 10.0.8 ERC, both
  parity DRC runs and the schematic and layout checks passed. Confirm
  on the first assembled board using the isolated fixture. Establish the
  actual error before choosing any wire compensation. Stage 5 remains open.

## v0.4.0 · 29 December 2026

1. **Correct ADC startup and idle behavior.** Enable LFTRIG before ADEN.
   ST specifies a 100 µs idle limit without rearm. Earlier images left
   this off during the 20 ms acquisition schedule.
2. **Reduce noise without hiding a warning.** Four quiet rounds per burst,
   individual ratiometric conversions, validity checked before averaging.
   Use the lowest pressure and highest temperature for warning entry and
   require all four to agree on clearing. No data log or flash writes.
3. **Handle intermittent connections.** Flag large temperature steps.
   Permit a valid warning to return promptly after one fault and hold
   ERR on renewed interruption until the signal stabilizes. Check
   cranking inputs and repeated resets in the instruction model.
4. **Quantify timing.** The [test report](RELIABILITY.md) records calculated
   results for 6,000 step phases, 65,536 noise patterns, 23 linked-image
   scenarios and the bench measurements still needed. The first board
   remains unprogrammed. No vehicle or production approval.

## v0.5.0 · 29 December 2026

1. **Share the display logic.** The STM32 and [offline simulator](sim/README.md)
   use the same conversion, monitor, frame decision and 128 × 64 drawing
   code. Only the simulator synthesizes ADC codes. Keep nominal calibration,
   warning settings, the analog path and the no-logging policy unchanged.
2. **Inspect warning behavior.** Provide seven scenarios with selectable
   speed, frame stepping, deterministic seeking and manual sensor inputs.
   Show warning intervals derived from the simulated decisions. Keep the
   [preview](sim/combined-warnings.gif) separate from the enclosure mockup.
3. **Verify the representation.** Check native and WebAssembly results,
   the browser pixel mapping and selected emulated Arm SPI payloads.
   Actual screen orientation, brightness, readability and latency remain
   open until stage 5 on the assembled board.

### Display review · 29 December 2026

Add an eighth scenario for warning thresholds near a rounding boundary.
The [inspector](sim/README.md#inspect-a-scan) separates the latest measured
values from the last displayed frame. Compare the existing 14-pixel
numbers with a 20-pixel alternative under identical warnings. Keep this
experiment in the simulator because the larger glyphs increase the number
of illuminated pixels. No changes to target layout, warning logic or
calibration. Assess the actual display load and readability on the bench.

## v0.6.0 · Electrical simulation · 29 December 2026

Keep the original 14-pixel digits on the dashboard and in the default
simulator view. Preserve the independent analog pressure circuit and live
data only. Use nominal FULL Rev J values unless a test states otherwise.

1. Recheck both pressure paths and the separately biased NTC against the
   live KiCad netlist, board and fitted BOM. Compare pull-up alternatives
   against Bosch's 4.6 kΩ recommendation and shared bias headroom.
2. Bound static pressure errors for selected component, sensor and harness
   scenarios. Sweep pressure and excitation filter response across one
   scan period with four independently sampled pairs and the real monitor.
3. Exercise disturbances in the desktop player. Keep them separate from
   settled controls. Plot inputs, analog response, conversions and held
   OLED values. Retain the actual thresholds and recovery rules.
4. Flag recommended hardware changes to the owner and record them in
   [PCB-SUGGESTIONS.md](PCB-SUGGESTIONS.md) with evidence, consequences and
   discriminating bench tests. Keep proposals separate from the KiCad
   project and order files.

## v0.7.0 · Power and restart · 29 December 2026

1. Check GPIO state, display sequencing, ADC calibration, timing order
   and reset flags against the linked images. Require invalid readings
   until a complete burst has been published.
2. Interrupt startup, conversion, live updates and shutdown. Restart
   with dirty SRAM. Exercise low excitation, a bad reference, PA1, PA8,
   a blocked SPI peripheral and an ADC timeout after a valid reading.
3. [Power checks](POWER.md) cover 33 runs with synthetic peripherals.
   Physical power loss, reset levels, rail behavior, current and the
   isolated switch remain open. No shutdown log or flash writes.

## v0.8.0 · Robustness and regression · 29 December 2026

1. **Make stopped acquisition unambiguous.** Invalidate all live readings,
   raw codes, extrema and durations after a failed burst. Expose a volatile
   stop reason and failed round. Inject watchdog setup, ADC calibration,
   readiness, channel selection and hardware overrun faults.
2. **Verify the simulator against the dashboard.** Compare all 20 ADC codes
   as input stimuli, both converted readings and fault flags on every
   scan, and the transmitted pages and redraw cadence. Show the filter
   response near a burst separately from the 50 Hz readings.
3. **Run the [automatic verification](VERIFICATION.md).** Check over one
   million scans, repeated timer rollover, linked-image faults, calibrated
   fixtures, sanitizer builds and reproducible binaries. KiCad 10.0.8
   ERC, saved and refilled DRC with parity, connectivity, both variant
   BOMs, supply calculations and layout checks passed. No CAD changes.

## v0.8.1 · Larger digits and repeating warnings · 29 December 2026

1. Use 12 × 20 numerals on U4 and in the simulator. Remove the divider
   between the rows while keeping both measurement bars.
2. Repeat a 240 ms full-screen inversion every 500 ms while a warning
   qualifies. Keep key-on LOW steady until pressure has been established.
   Compare the dashboard with a lower-coverage edge pulse on the same scan.
3. Check sustained alerts, transitions, timer wrap, SPI output, pixel counts
   and display faults. Record the [power decision](PCB-SUGGESTIONS.md#4-oled-current-limit)
   before trying either style on the physical panel.

## v0.9.0 · Waiting for the first FULL assembly

Begin [stage 5](#work-sequence-and-acceptance) on the isolated fixture.
Use only the external ST-LINK on the Nucleo. Preserve the 20-pixel digits,
nominal calibration, warning rules and independent hardware pressure
path until measured data are available. Measure the sensor supply and
return, U13, ADC settling and panel current before deciding whether to
adopt any [component proposals](PCB-SUGGESTIONS.md).
