# FULL power-up, interrupted operation and restart

**29 December 2026 · v0.8.1 checks · SCHEM-18 Bench Rev J · OIL LINK rev.1.0.1**

Run `make smoke` from `firmware/` with the [Arm toolchain and Unicorn](README.md#build-and-test).
The [test harness](tests/smoke.py) runs the linked Thumb images from their
reset vectors. All 49 runs passed in software, including six deliberate
interruptions. The suite covers the four nominal images and two builds
with a synthetic calibration. No probe or vehicle is involved.

The emulator supplies GPIO, ADC and SPI register values and advances a
software tick. It checks instruction behavior and event order. Timing,
power rails, resets and panel output still need physical measurements.

## What happens at startup

1. [Board initialization](src/board.c) takes PB4 and PB5 low and makes
   the five OLED signals low GPIO outputs before taking control of PA3.
   The bench image holds PA3 low. The corner and live images enable it.
   **R52 can enable U10 while the MCU is still in reset.** Firmware cannot
   control this initial ramp.
2. Before the first watchdog reload, both readings must be invalid and
   the published scan count zero. [main.c](src/main.c) captures the full
   `RCC_CSR` in `bench.reset_csr` before requesting flag clear with RMVF
   (bit 23). The harness injects PINRSTF (26), PWRRSTF (27) and IWDGRSTF
   (29) individually or in combinations and checks the snapshot and clear
   request against [ST's register definitions](https://github.com/STMicroelectronics/cmsis-device-g0/blob/f576c24e123edf3332988ecd49512c0f35f85186/Include/stm32g031xx.h#L4796-L4813).
   The flags do not measure dip depth, duration or sequence. The tests
   assume no brownout threshold, watchdog expiry time or option-byte settings.
3. Eight calibration passes complete before PB4 enables U8. PA0, PA2,
   PA6 and PB7 must be analog with no pulls. At least 50 software ticks
   separate U8 enable from the first conversion and from OLED reset release.
4. On a working display path, SPI starts with CS high and PC6 low.
   [The driver](src/display.c) releases PC6, waits at least ten ticks,
   sends display-off, clears all 1,056 bytes of controller RAM and then
   sends display-on. Acquisition follows initialization. Transfers stay
   outside the four-round ADC burst.

## Simulated crank and recovery

The crank case varies the input codes independently. The 6 V value is
for PB7 after D2. It cannot establish that the actual converter can keep
U4 alive at that voltage. PA1 is the active-low U3 fault input.

| Burst | Injected condition | Expected `bench.latest` |
|---|---|---|
| 1 | Nominal | 5.0 bar and 20 °C |
| 2 | Protected input near 6 V | Both readings remain valid |
| 3 | Input still low and excitation near 4.5 V | Pressure invalid, temperature valid |
| 4 | VREFINT code implies VDDA below 3 V | Both invalid, reference fault |
| 5 | Restore nominal codes with PA1 low | Both invalid, sensor fault |
| 6 | PA1 high and inputs nominal | Fresh valid conversions |

With these normal values, the display waits for 400 ms of valid bursts
before restoring both digits at burst 26. The [warning rules](WARNINGS.md#display-behavior)
cover immediate LOW and HOT indications. The separate `brownout` case
injects a bad reference code while the CPU continues running. It exercises
the measurement validity check only.

## Abrupt loss and controlled shutdown

The harness stops execution at six register writes in successive runs.
It interrupts the fourth ADC calibration, PC6 release, byte 529 of the
initial RAM clear, conversion 27, byte 513 of the second live frame and
the PA3 disable write during fault shutdown. At each stop it checks that
no partial burst has been published or rewarded with a watchdog reload.
The next run starts a fresh CPU and peripherals with the previous SRAM
contents. This deliberately challenges startup clearing without assuming
that a real power loss retains SRAM. The last run must clear display RAM
again and produce a valid nominal frame.

The suite also injects two faults while the MCU can still execute.

- If completion is missing on conversion 39, the first burst remains
  the only completed scan. Firmware invalidates the readings, disables
  U8 and the panel and withholds further watchdog reloads.
- PA8 low partway through a live update stops the panel. If SPI stays
  busy, the driver asserts PC6 low before resetting SPI1. Both paths
  return all five signals to low GPIO outputs before disabling U10.
  Acquisition continues and the panel stays off even when PA8 returns
  high. [U10 Table 8-1](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=12)
  allows the fault output to stay high-impedance during current limiting.
  A high PA8 cannot establish a healthy display supply.

In v0.8.0 five additional cases hold the watchdog configuration busy,
stall calibration pass four, withhold ADC ready, withhold channel-ready
or assert the ADC overrun flag during round two of a second burst.
Each must report the expected [stop reason](README.md#swd-observations),
invalidate the readings and extrema, clear the raw codes and durations
and stop reloading the watchdog. A deadline violation is tested separately
from ADC overrun. Startup and every normal reload require STOP_NONE.

In v0.8.1 both dashboards repeat six complete 500 ms periods in the
held LOW + HOT test. At startup, LOW alone remains steady throughout
55 scans. When PA1 reasserts 460 ms after the first fault, ERR shows
immediately and the second flash starts at 500 ms. The same images
shut down the panel if PA8 asserts or SPI TXE stalls during the pulse.
A separate sensor fault verifies full inversion with a calibrated
dashboard. See [SPI checks](VERIFICATION.md#startup-acquisition-and-display).

An abrupt loss of MCU power can interrupt any instruction. There is no
guaranteed final screen clear, completed frame, shutdown sequence or saved
log. SWD fields describe the current boot only. U4 has no command or
readback path to the isolated switch. The emulator cannot demonstrate
that the analog hardware remains powered or trips correctly.

## Physical checks still open

Follow the [isolated bench procedure](../pcb/docs/bench-checks.md#full-supply-and-adc-checks)
with the vehicle disconnected. Scope the protected input, J2.3, C21,
J3.2, NRST, PB4, PA3, PC6 and SPI during cold start, a controlled input
dip, recovery and power removal mid-transfer. Compare reset flags and
first fresh readings after each restart. Check for backfeed, rail
collapse, display current limiting and repeated restarts. Include
[sustained warning flashes](PCB-SUGGESTIONS.md#4-oled-current-limit)
with the real panel after checking startup and edge mode. Observe the
loaded isolated contact separately with U4 running, halted and unpowered.
Stop on unexplained contact activity or any out-of-limit condition.
