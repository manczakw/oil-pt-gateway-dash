# FULL firmware notes · SCHEM-18 Bench Rev J

**29 December 2026 · v0.8.1 bench firmware.** Rev J retains the MCU pin map and connects U4 directly to the 3.3 V rail after R16. Start with [MCU and ADC](../pcb/04-mcu-and-adc.kicad_sch) and [SPI OLED](../pcb/05-spi-oled.kicad_sch). No firmware has run on this board. FALLBACK has no MCU. The isolated switch must open on a low-pressure trip with firmware halted, reset or absent. Software cannot read the contact, the OPEN LED or U15 current. Display measured pressure and data validity separately from any inferred threshold.

## First flash

1. Complete [supply checks](../pcb/docs/bench-checks.md#full-supply-and-adc-checks) with R16 open, then fit R16 with power off. Leave the Bosch sensor, OLED and vehicle harness unplugged. Use a current-limited supply and a separate isolated receiver fixture.
2. J4 is five unpopulated 2.54 mm holes. From above with J1 upper left, **pin 1 is on the right**. Use an SWD fixture with NRST. Connect the probe reference to the powered board. Do not feed 3.3 V into J4.
3. Connect under reset. Keep SWD, flash boot and external reset available. Empty flash can invoke the ROM loader, whose interfaces overlap PA2/PA3 and PB7. Verify a cold boot with the probe removed. Start on HSI16. There is no external crystal or dedicated UART header.
4. Start with PB4 and PB5 low. Configure the four ADC inputs in analog mode with no pulls before asserting PB4. Check the two fault flags and blink PB5. Keep the display disconnected until the readings are stable. Inspect the latest raw scan, fault flags and timestamp over SWD.

| J4 pin | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Signal | VTref | SWDIO | SWCLK / BOOT0 | NRST | GND |
| U4 | +3V3 at U4.3 | PA13 · 20 | PA14 · 21 | PF2 · 5 | Board ground |

The [STM32G031G8U3 datasheet](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=33) gives the UFQFPN28 pinout. Use the small-package PB7 row in Table 12 and AF0 for SPI1. See [boot modes](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=15).

## Settings across power cycles

U4 shares 64 KiB of internal flash between firmware and data. For occasional settings such as OLED brightness and display calibration, consider reserving two [2 KiB pages](https://www.st.com/resource/en/reference_manual/rm0444-stm32g0x1-advanced-armbased-32-bit-mcus-stmicroelectronics.pdf#page=71) in the linker script. That would leave 60 KiB for code and constants. No space has been reserved yet.

Use [ST’s EEPROM emulation guidance](https://www.st.com/resource/en/application_note/dm00311483.pdf) to keep a valid copy through interrupted writes. Save changed settings while power is stable. Test power cuts during writes and page swaps, and preserve the pages during firmware updates. Keep live samples in RAM. [ST specifies 10,000 erase cycles per page from −40 to +105 °C](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=67). Stored settings must never affect the independent pressure switch.

## Live data only

The firmware uses four five-channel rounds per 20 ms burst. Each pressure result uses the excitation in its own round. Only the valid burst means, extrema, fault union, final raw round, current filter and warning state and health diagnostics are exposed over SWD. A bad round invalidates the affected measurement for the burst. LOW and HOT use the pressure minimum and temperature maximum. There is no sample history, statistics window or flash logging. Use external instrumentation for the separate 1,024-sample bench noise checks.

The [redraw rule](src/frame.h) runs every 20 ms. Send a frame after 100 ms or immediately on a warning or polarity change or an urgent measurement. The desktop model and U4 use this same decision to keep the warning pulses in sync. The rule assumes an active panel and a successful transfer. Only U4 checks the physical driver.

## Pin map

| U4 pad | GPIO | Role | Firmware choice |
|---|---|---|---|
| 6 | PA0 | ADC1 IN0 · pressure | R17, J2.2 divided by 2 |
| 8 | PA2 | ADC1 IN2 · temperature | R25, NTC voltage with 4.7 kΩ bias |
| 12 | PA6 | ADC1 IN6 · excitation | R55, 0.4 × J2.3. Never enable SPI MISO here |
| 27 | PB7 | ADC1 IN11 · input | R60, voltage after D2 and before F2 divided by 11 |
| 24 | PB4 | U8 enable | High enables all four independent signal paths |
| 7 | PA1 | U3 fault | Active-low input, external pull-up |
| 9 | PA3 | U10 display enable | High enables. R52 pulls high during reset |
| 16 | PA8 | U10 fault | Active-low input, external pull-up |
| 10 | PA4 | J3.3 · chip select | GPIO, active low |
| 11, 13 | PA5, PA7 | J3.4, J3.5 · clock, data | SPI1 AF0, transmit only |
| 15 | PB1 | J3.6 · data/command | High for data, low for commands |
| 17 | PC6 | J3.7 · OLED reset | Active low |
| 25 | PB5 | D30 debug | Low-speed push-pull, high lights it. Avoid edges during conversions |

## Measurements

- Keep [VREFBUF disabled](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=16). This package ties VREF+ internally to VDD. Pin 3 supplies both digital and analog circuits. The VREFINT measurement channel remains available.
- Start with 12-bit ADC1 at 8 MHz and 160.5 sampling cycles (20.06 µs). Nominal DC source resistances including the 33 kΩ series parts are about 38 kΩ on pressure, up to 47.7 kΩ on NTC, 45 kΩ on excitation and 42.1 kΩ on battery before U8 resistance. [ST Table 60](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=80) lists 50 kΩ at 160.5 cycles and 33 kΩ at 79.5 cycles at 35 MHz. Verify settling with steps and reversed scan order.
- Enable [LFTRIG before ADEN](https://www.st.com/resource/en/reference_manual/rm0444-stm32g0x1-advanced-armbased-32bit-mcus-stmicroelectronics.pdf#page=362). The first conversion after settling and each 20 ms acquisition exceed the [100 µs maximum idle interval](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=79). Rearm on each software trigger. Preserve PCLK/2 and set CFGR2 with the ADC disabled per [ES0487 §2.5.4](https://www.st.com/resource/en/errata_sheet/dm00625293-stm32g031x4-x6-x8-device-errata-stmicroelectronics.pdf#page=10).
- Calibrate after supply stabilization. Configure CFGR1/2 with ADEN clear. Allow at least 12 µs for [VREFINT startup](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=48). With 12-bit codes, estimate VDDA as `3.0 V × VREFINT_CAL / IN13`. Read the [factory word at 0x1FFF75AA](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=25) and [internal channel 13](https://github.com/STMicroelectronics/stm32g0xx-hal-driver/blob/master/Inc/stm32g0xx_ll_adc.h#L686). Compare the estimate with voltage measured at C21 under each OLED load.
- Wait for the external filters and sensor. The NTC filter alone can take about 35 ms for five nominal time constants. Pair IN0 and IN6 while SPI and DBG are quiet. Reject stale or saturated samples, an asserted sensor fault, an invalid reference and missing or out-of-range excitation before division. Show invalid data explicitly. Use a timestamp and the MCU’s own watchdog to detect a stalled acquisition loop.
- With `Vn = INn × VDDA / 4095`, nominal board-side excitation is `2.5 × V6` and protected battery is `11 × V11`.

### Pressure normalization

The [PST-F 1 pressure output](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=1) scales with sensor excitation. On [sheet 04](../pcb/04-mcu-and-adc.kicad_sch), R54/R3 halve J2.2 at IN0 and R72/R73 pass 20/50 of J2.3 at IN6. Take the two codes from the same scan. Check excitation first. The ADC reference cancels in the ratio.

- `Vout / Vs = (2 × IN0) / (2.5 × IN6)`
- `pressure_5v_mv = 4000 × IN0 / IN6`
- `bar = (0.8 × IN0 / IN6 − 0.1) / 0.08`

These expressions assume nominal components and negligible harness losses. The second expression gives the equivalent sensor output at exactly 5 V for SWD inspection. Firmware converts the full ratio directly to pressure before display rounding. At 5.00 V excitation, 0.50 / 2.50 / 4.50 V at J2.2 give 0 / 5 / 10 bar. A fixed 2.50 V signal can imitate 5 bar. J2.3 cannot reveal cable drop or ground offset at the sensor. Different filter time constants also limit accuracy during rail transients.

### Temperature curve

[Sheet 02](../pcb/02-bosch-and-harness.kicad_sch) connects R4 from U13's nominal 2.5 V bias to J2.5. R57 and R44 feed a high impedance input. Calculate `Rntc = 4700 × V2 / (Vbias − V2)` in ohms using VREFINT-corrected VDDA. Using J2.3 in this equation would introduce a false dependence on sensor excitation. Reject shorts, opens and out-of-range inputs. Keep all 20 [Bosch table points](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=2) from −40 to 150 °C. The SWD field `ntc_deciohm` is in tenths of an ohm.

Between adjacent points, assume a local [NTC beta model](https://www.tdk-electronics.tdk.com/download/2999750/740594dd4ec109808826d1b5c774b3f6/ntc-thermistors-readout-trimming-an.pdf#page=4). Interpolate log resistance against reciprocal absolute temperature. Bosch supplies the endpoints. This interpolation is an engineering choice. For cold and hot resistances C and H and the modeled temperature midpoint resistance M, use `k = round(128 × (C − M) / (M − H))`. The fraction of the 10 °C interval is `128 × (C − R) / (128 × (C − R) + k × (R − H))`. The MCU needs only 19 weights and integer arithmetic. The host test independently computes the midpoints and checks all 448,060 distinct in-range resistance codes.

U4 cannot measure U13 directly. Verify the bias under load and R4 before adjusting the compile-time nominal values. Check connector and wire resistance, clamp leakage and settling, especially near 120 °C where the NTC is only 113.3 Ω.

### Optional board and harness calibration

The nominal images use the above divider ratios and zero cable corrections. Separate calibrated builds use measured pressure and excitation gains, U13 voltage and R4 resistance. With a measured harness, subtract feed and return drops from the supply. Add signal drop and subtract return lift from the pressure signal. Subtract the same return lift from V2 in the NTC numerator only, then subtract the NTC signal wire resistance. Loaded return lift already includes the return wire. Both measured board supply and estimated sensor supply must pass the 4.75–5.25 V screen. An invalid profile suppresses both oil readings. Verify the actual voltage at Bosch pins 3 and 4 separately. The hardware switch thresholds never change.

## Display and faults

F2 has no fault pin. PB7 senses the shared input upstream of F2, so a valid reading cannot confirm buck input voltage. A [PTC trip and recovery](../pcb/docs/bench-checks.md#input-protection) can reset U4. Invalidate previous readings on every restart and wait for fresh, qualified samples before displaying pressure.

Allow for a slower J3.2 ramp with the 10 µF C15. R52 enables U10 during reset. Hold display reset low, keep SPI idle and release reset only after the measured worst-case supply ramp plus the panel's required delay. Validate cold starts and restarts. Firmware cannot prevent the first ramp while the MCU is in reset.

Use the [seven-pin crossover](../pcb/docs/wiring.md#wiring) for the white [Raystar REA012864AEWAP3N0](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=7). It uses a CH1116, 128 × 64 pixels and a 1,024-byte monochrome buffer. Release reset with CS high after the rail settles. Initialize with the panel blank, clear RAM and set low contrast before enabling the display. Verify column offset 4 from the page 12 example with corner pixels. Limit contrast to the [bench-tested range](../pcb/docs/bench-checks.md#full-supply-and-adc-checks). The earlier yellow panel’s 50 mA figure does not apply to the white module.

[Full flash](src/screen.c) complements the 1,024 visible bytes in place after drawing the outlined warning labels. The CH1116 stays in normal mode. There is no all-on command or power cycle. Each eligible warning keeps the shared [240 ms on, 260 ms off sequence](WARNINGS.md#display-behavior) running. Both dashboard images start at contrast `0x08`. Try the lower-coverage `dashboard-edge` first and follow the [OLED measurement sequence](PCB-SUGGESTIONS.md#4-oled-current-limit) before a sustained full flash.

Before cutting display power, finish the transfer, hold reset low and drive all five signals low. Use a timeout for TXE high and BSY low before disabling SPI. Check [ST ES0487 §§2.5 and 2.12](https://www.st.com/resource/en/errata_sheet/dm00625293-stm32g031x4-x6-x8-device-errata-stmicroelectronics.pdf#page=10) against the actual silicon revision.

[U10 Table 8-1](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=12) allows PA8 to stay high during current limiting. Measure J3.2 and current during startup and bright scenes. R48 sets approximately 100 mA typical. Likewise [PA1 reports U3 faults](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=7), without reporting the full analog qualification result. With analog and digital power valid, fitting R133 should [assert PA1 low](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=23) through U3 shutdown. With U3 removed for the [R136 bypass](../pcb/docs/bench-checks.md#bench-debug-links), R58 can still pull PA1 high. Treat fault data as invalid in this configuration. Test recovery independently of the display task.
