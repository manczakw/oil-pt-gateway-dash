# OIL LINK v0.4.0 · response and fault checks

**29 December 2026 · FULL Rev J · software and circuit models only**

Run `make check` and `make smoke` from `firmware/`. These exercise the
conversion and monitor on the Linux host and the linked images in an
Arm instruction model. No USB device is accessed. Actual ADC settling,
power transients, reset thresholds, SPI timing and light output still
need the assembled board.

## Acquisition

Every 20 ms, take four rounds of IN0, IN6, IN2, IN11 and IN13 with SPI
and the debug LED quiet. Single conversions keep pressure and excitation
adjacent. Set LFTRIG before ADEN because the [100 µs idle limit](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=79)
is much shorter than the gap between bursts. [RM0444 §15.4.6](https://www.st.com/resource/en/reference_manual/rm0444-stm32g0x1-advanced-armbased-32bit-mcus-stmicroelectronics.pdf#page=362)
describes the rearm cycle. The smoke tests check both the clock and
LFTRIG bits at each conversion.

Convert every [round](src/measure.c) independently before taking the
[mean](src/burst.c). Keep the minimum and maximum of valid measurements.
One invalid member suppresses the affected row for this burst. A bad
reference or PA1 suppresses both rows. A bad excitation suppresses only
pressure. Any detected PA8 fault shuts down the panel until reset without
stopping acquisition. A bad PB7 input alone does not determine oil validity.
A missing ADC conversion or an acquisition taking at least 20 ms through
the warning decision disables U8, blanks the panel and withholds the
watchdog reload. A slow redraw can still delay a later burst.

The [noise test](tests/test_burst.c) exercises all 65,536 sign patterns
for independent ±2-count errors on IN0, IN6, IN2 and VREFINT over four
rounds. The nominal inputs are 3.4 bar, 100 °C, 5 V excitation and 3.3 V
VDDA. These are standard deviations before the display filter.

| Measurement | Single round | Four-round mean |
|---|---:|---:|
| Pressure | 0.00707 bar | 0.00410 bar |
| Temperature | 0.702 °C | 0.352 °C |

Correlated ripple, leakage and calibration errors can survive averaging.
See [ST AN2834](https://www.st.com/resource/en/application_note/an2834-how-to-optimize-the-adc-accuracy-in-the-stm32-mcus-stmicroelectronics.pdf)
for ADC accuracy considerations. Four closely spaced rounds still leave
a gap between bursts. A transient can occur entirely inside that gap.
The independent hardware pressure path remains essential.

## Pressure response

The [phase test](tests/test_response.c) starts each sustained voltage
step at J2.2 at 2,000 offsets, 10 µs apart. It uses the actual C conversion
and warning functions. The [Rev J pressure filter](../pcb/04-mcu-and-adc.kicad_sch)
has a nominal time constant of (R54 ∥ R3) × C9 = 5 kΩ × 470 nF = 2.35 ms.
Excitation stays at 5 V. Its separate 1.20 ms filter will respond
differently during a supply change.

The model allows 112 µs per round. Each ADC operation takes 160.5 sampling
cycles plus 12.5 conversion cycles and one rearm cycle at 8 MHz, plus
nominal trigger and result latency. Pressure is sampled about 20 µs into
each round. The table ends at the last conversion of the first qualifying
burst. It excludes the transducer, code execution, scheduling delays,
drawing, SPI and optical response.

| Simulated pressure change at J2.2 | Earliest qualifying burst end | Latest qualifying burst end |
|---|---:|---:|
| 5.0 → 0.0 bar | 2.488 ms | 22.478 ms |
| 5.0 → 1.0 bar | 3.858 ms | 23.848 ms |
| 5.0 → 1.7 bar | 8.168 ms | 28.158 ms |

A valid crossing can request a redraw within the same acquisition cycle
even when only round four crosses. The 1 MHz [SPI driver](src/display.c)
sends eight pages, each with three command and 128 data bytes. The wire
time alone is 8.384 ms per frame. The first three pages contain the
pressure badge. Controller refresh and actual visibility remain unknown.
There is no guaranteed maximum end-to-end delay.

## Intermittent signals

The [Bosch sensor data](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=2)
give a 9 s thermal response from 10% to 90% in a 20–100 °C oil step. The
10 °C discontinuity test is a provisional way to flag a loose connection.
Bosch gives no guaranteed maximum slew for this installation. A single
step in a resistor substitution test can therefore produce an intentional
ERR. See [warning priorities](WARNINGS.md#display-behavior). A rising step
alone never suppresses a valid HOT. Repeated faults can hold ERR until
400 ms of continuous valid data. A plausible wrong signal can still pass.

[Linked-image tests](tests/smoke.py) exercise a simulated drop of the
protected input to 6 V, loss of excitation, invalid VDDA and recovery.
They inject ADC codes independently. They do not predict how the buck,
eFuse or sensor will behave at 6 V. Other cases include an intermittent
NTC, a fourth-round warning, an additional drop with LOW already active,
missing EOC on conversion 19 and a full missed acquisition period. Two
successive simulated resets carry the previous SRAM into a new startup
to check that old warnings, readings and framebuffer contents are cleared.
The reset flags are injected. No option bytes are changed.

## Measurements still needed

1. Follow the [isolated bench procedure](../pcb/docs/bench-checks.md).
   Use current-limited supplies, a sensor simulator and an isolated
   receiver fixture. Keep the vehicle disconnected.
2. Check settling and compare the first and fourth rounds under constant
   inputs. Repeat the external 1,024-reading noise checks with the panel
   disconnected, off, static and updating. Check the estimated ADC rail
   against C21. Check `bench.missed_periods` and [SWD timing fields](README.md#swd-observations).
3. Apply known pressure steps at J2.2 with the real sensor unplugged.
   Observe the step, SPI CS and SCK on one timebase. Use a photodiode on
   the LOW badge to measure time to visible output. Sweep phase. Test
   both normal operation and an already active LOW. Check rail sag,
   display current, repeated resets and contact state independently.
4. Verify startup, shutdown, watchdog reset and recovery at controlled
   supply ramps. Repeat the low pressure test with U4 halted. Stop on
   unexpected contact activity or any supply or current limit violation.
