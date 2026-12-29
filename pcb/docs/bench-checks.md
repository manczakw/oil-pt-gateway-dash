# SCHEM-18 · How the pressure switch is checked

**28 December 2026 · SCHEM-18 · Bench Rev J · Calculated targets only. No bench results yet.**

Read [the watchdog drawing](../03-watchdog-and-ecu-switch.kicad_sch) with [page 3 of the complete drawing](../02-bosch-and-harness.kicad_sch) for the sensor current amplifier. The desired behavior is an open contact at low pressure and a closed contact at adequate pressure. Confirm the BGB switch and receiver thresholds, polarity, timing and load before setting acceptance limits.

## What should happen

The [Bosch transfer function](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) at 5.00 V is 0.500 V plus 0.400 V per bar. J2.2 feeds both pressure dividers. A is half the input. B is 24.9/59.7 of the input. The table assumes valid supply and current, settled filters and negligible cable loss.

| Simulated pressure | J2.2 | A at U5.7 | B at U5.9 and U14.5 | Expected contact J2.4 to J2.1 |
|---|---:|---:|---:|---|
| Zero | 0.500 V | 0.250 V | 0.209 V | Open |
| 1 bar | 0.900 V | 0.450 V | 0.375 V | Open |
| 1.4 bar | 1.060 V | 0.530 V | 0.442 V | Near transition. Measure both directions |
| 2 bar | 1.300 V | 0.650 V | 0.542 V | Close after qualification |
| 10 bar | 4.500 V | 2.250 V | 1.877 V | Remain closed |
| Signal at excitation | 5.000 V | 2.500 V | 2.085 V | Open on overrange |

| Automatic check | How to observe it |
|---|---|
| Excitation | [U18](https://www.ti.com/lit/ds/symlink/tps3702.pdf#page=21) checks J2.3 through R75. Nominal trips are 4.80 V falling and 5.20 V rising. Check recovery separately. Measure the actual supply across Bosch pins 3 and 4 too. J2.3 cannot see the cable drop. |
| Current measurement | [U15](https://www.ti.com/lit/ds/symlink/ina180.pdf) amplifies the drop across 1 Ω R89 by 200. At 10 mA, expect 10 mV across R89, 2 V at U15.1 and 1 V at U5.11. U5D compares U5.11 against about 0.526 V at U5.10. The nominal 5.26 mA minimum includes board loads. It cannot prove the pressure conductor is intact. |
| Pressure | U5A needs A above 0.529 V, U5B needs A below 2.347 V and U5C needs B above 0.441 V. The thresholds track J2.3. All six fault outputs share one line. Probe the individual input pairs to identify a failed condition. |
| Restart | [U14](https://www.onsemi.com/pdf/datasheet/ncv308-d.pdf#page=7) also checks B against its own 405 mV threshold. Watch `RAW_OK` at Q4.1 and `WATCHDOG_GATE` at Q1.1. With valid B, the latter should rise about 20 ms after the former. A raw fault disables Q4 without this intentional delay. Measure time to open including filtering and output response. |

## Source ratings and disconnects

**Power off, unplug external sources and discharge both sides before lifting or refitting a link.** Confirm which pad is still live on the next power-up. A dark load-side LED does not establish that the regulator is off. Check for backfeed through SWD, display and sensor pins.

| Device | Current shown on the schematic | What opening the link disconnects |
|---|---|---|
| J1 and [D2](https://www.vishay.com/docs/94836/vs-10mq100hm3.pdf#page=1) | D2 is rated 1 A average at 50% duty with the SMA lead at 126 °C under the specified mounting conditions. Select the external fuse for the actual harness and load. | Disconnect J1 to remove the normal input. Verify the fixture separately. |
| [U1, 5 V LDO](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4) | 150 mA IC maximum | R1 separates the analog loads from U1.3 and C2/C3/C55. Both builds require R1. |
| [F2, digital input PTC](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-ptsa1206-automotive-surface-mount-resettable-fuse-data-sheet-elx1049-en.pdf#page=2) | Hold current 160 mA at 23 °C, 60 mA at 85 °C | On FULL, lift F2 with power off to disconnect the buck input including C40–C42. |
| [U16, 3.3 V buck](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=4) | 600 mA IC maximum | R16 separates digital loads from L1, C46/C47, C56/C57, C6 and U16.3 feedback. Fit R16 on FULL only. |
| [U3, sensor supply](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=20) | 25.4 mA nominal overload with R85 at 261 kΩ and R34 fitted. Bosch lists 12.5 mA sensor current. | R37 disconnects J2.3 and its board loads. Keep C5 at U3.10. R34 sets the limit and must stay fitted. |
| [U10, OLED switch](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=13) | 100 mA typical limit with R48 at 10 kΩ. The white OLED can exceed this setting. See [display checks](#full-supply-and-adc-checks). | R38 disconnects J3.2. C29 stays at U10.5. FULL only. |
| [U13, 2.5 V reference](https://www.diodes.com/datasheet/download/LM4040.pdf#page=2) | 15 mA maximum recommended shunt current | Keep the clamp and bias connected. No external load allowance. |

**Continuous board current remains unverified.** At 14.4 V after D2, U1 at its IC maximum would dissipate approximately (14.4 − 5) × 0.150 = 1.41 W before ground current. Check startup, simultaneous loads, indicator current, voltage drop and temperature on each build before assigning spare current.

## Input protection

Use one externally fused, current-limited 12 V fixture with overvoltage and inrush protection. Keep the vehicle disconnected. U1 and F2 share `VBAT_PROT` after D2. A buck fault can collapse the analog supply or clear the external fuse before F2 heats up.

- **Both builds.** [D1, Taiwan Semiconductor LSMC24CAH](https://services.taiwansemi.com/storage/resources/datasheet/LSMC24CAH_C2512.pdf) shunts transients at J1. Its typical 24 V clamp at 170 A for a 10/1000 µs pulse does not bound the initial peak or disconnect sustained overvoltage. Have a qualified lab capture D1 recovery, D2 output and both rails under the intended transients. At [U16 VIN](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=4), 36 V is the operating ceiling and 38 V is the absolute maximum.
- **FULL only.** F2, Eaton PTSA120648V016, replaces U17. [The PTC](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/brochure/eaton-resettable-ptc-white-paper.pdf#page=2) heats into a high-resistance state, passes residual current and can recover after cooling. It provides no controlled ramp, precise current limit, overvoltage cutoff, reverse blocking or permanent disconnect. At 23 °C in still air, 450 mA is the trip rating. The 400 ms maximum applies at 1 A. A trip between hold and trip ratings is uncertain. A current-limited buck fault may never trip it.
- **Check before loading.** F2 limits are 48 V, 10 A maximum prospective fault current and 85 °C maximum ambient. Check available fault current, harness fuse coordination and D2 pulse limits first. Use a protected dummy load within verified fixture and board ratings. Avoid direct shorts. Compare F2 voltage drop, buck startup and input current cold, hot and after recovery. Monitor J2.3, `RAW_OK` and the isolated receiver at valid and low pressures. Stop on rail collapse, overheating, unexpected contact changes or repeated resets. Remove power, clear the fault and allow cooling before restarting.

## RAW_OK debug links

**Fit all six on FULL and FALLBACK.** The assembly maps highlight the six 0402 links in gold. Each is 0 Ω. A missing link or open joint masks a fault and can allow false closure. Use only a current-limited bench setup with the vehicle disconnected and a floating receiver simulator. Change links with power off and rails discharged.

| Link | Pad 1 source | What pulls it low |
|---|---|---|
| R126 | U5A pin 1 | Pressure A too low |
| R127 | U5B pin 2 | Pressure A above range |
| R128 | U5C pin 14 | Pressure B too low |
| R129 | U5D pin 13 | Sensor branch current too low |
| R130 | U18 pin 1 · UV | Sensor excitation too low |
| R131 | U18 pin 6 · OV | Sensor excitation too high |

1. Check the analog 5 V rail and comparator inputs first. Verify R137 is empty and free of solder bridges. All pad 2 ends share `RAW_OK` at Q4.1 and U14.3. R94 (10 kΩ) pulls it up and R95 (100 kΩ) biases it down. Keep both fitted. A low on the joined bus cannot identify the source.
2. Remove **one** suspect link. Its [U5 open collector](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=4) or [U18 open drain](https://www.ti.com/lit/ds/symlink/tps3702.pdf#page=3) can float when released. For a separate reading, connect a temporary 10 kΩ from pad 1 to board +5 V before powering up. Never force the bus high.
3. Compare pad 1 with pad 2 using board ground. Low on pad 1 with pad 2 high identifies the active inhibit. Both can stay low when multiple faults exist. U14 also senses pressure B directly and drives a separate `WATCHDOG_GATE`. A high bus alone does not establish closure. If all six outputs release but the bus stays low, inspect R94, R95, the Q4 gate and U14 MR for leakage or solder bridges.
4. Power down, remove the fixture pull-up, refit the link and check continuity before testing another branch. Restore all six before acceptance. Repeat the low-pressure, overrange, low-current, UV, OV and restart tests with the actual receiver simulator current monitored.

### Other isolation points

**Existing links.** Both builds have R1 for the analog 5 V load and R37 for the sensor feed after U3. Leave R34 fitted because it sets U3’s current limit with R85. FULL adds R16 after the 3.3 V feedback pickup, R38 on the switched display supply and R17, R25, R55 and R60 on the four ADC inputs. R59 separates PB4 from U8’s enables. Leave R16 open for the initial supply checks. Power down external interfaces and check for backfeed before opening a rail.

## Bench debug links

**Leave R133, R136 and R137 empty on both assemblies.** All three use the same 0402 0 Ω part as the watchdog links. Change one condition at a time with all power off and capacitors discharged. Disconnect the vehicle, real sensor, SWD and OLED. Use a single protected, current-limited board supply, a sensor simulator and a floating, current-limited receiver fixture. Keep J2.1 isolated from board ground.

| Link | Pad 1 → pad 2 | Purpose and expected result |
|---|---|---|
| R133 | U3.4 → GND | Shut down sensor power. Verify J2.3 falls, the contact opens and [PA1 reads low on FULL](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=23) with both rails valid. R51 still draws about 0.5 mA through R89 at 5 V. |
| R136 | `SENSOR_FEED` → U3.10 | Sensor bypass after R89 and before R37. U15 still sees branch current, but U3 no longer contributes its normal load or fault signal. |
| R137 | `RAW_OK` → GND | Force inhibit with R126–R131 fitted. Expect Q4 off, U14 reset, Q1 off, OPTO_K high and OPEN lit with +5 V present. |

**Buck isolation.** With F2 absent, verify that the analog watchdog operates and 3.3 V stays off. F2 pad 1 is on the shared protected input. Check for backfeed at pad 2. Power down and discharge before installing F2. Keep R16 open to check the converter separately from its loads. Do not bridge the PTC.

**Bypass only on a protected fixture.** Never combine the sensor bypass with shutdown. Remove or isolate U3 before bridging R136. SHDN alone cannot isolate U3. R136 defeats the sensor eFuse cutoffs, current limit and ramp. Provide external overvoltage, current and inrush limits. No raw battery, hot plugging or simultaneous feeds. Preserve R89, R37 and R34/R85. With U3 absent, R58 can hold PA1 high on FULL. Discard these readings for sensor calibration and protection acceptance.

**Forced inhibit.** R137 tests the downstream gates. It cannot prove any individual fault detector works. Never ground OPTO_K, which would bypass both gates. Measure voltage across R7 and the actual isolated receiver current. After removing R137 with power off, verify delayed closure only with valid inputs.

Restore U3 and the normal population including F2 on FULL. Inspect all links and repeat the individual veto, restart, protection and loaded contact checks. Keep the bypass and fault injection off any vehicle.

## Bench sequence

**Leave R16 open until FULL passes the [supply checks](#full-supply-and-adc-checks).** Verify the fitted codes first. Both builds use the industrial [LM4040C25FTA](https://www.diodes.com/datasheet/download/LM4040.pdf#page=2) at U13.

- Sweep the sensor load through the 5.26 mA threshold. Measure the 2.5 V node, U5.10, U5.11 and loaded contact at low and high temperature with the NTC near both ends of its range. R89, U15 and R90/R91 give a nominal 100 V/A at U5.11. The reference contribution alone is 5.183–5.343 mA using ±38 mV at the 100 µA datasheet test point. Include actual bias, clamp current, gain, offset and resistor errors when comparing with the measured good and disconnected loads. Recheck NTC calibration.
- Measure [U3 input thresholds](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=6) after R89. R6/R15/R24 give nominal 4.61 V startup, 5.65 V overvoltage cutoff and 5.27 V recovery. U18 separately checks J2.3. Never use the U3 thresholds as allowable sensor voltages.
- Check U3 overload limiting, automatic retry and contact response on the fixture. The [25.4 mA setting](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=20) is nominal. A short can briefly draw more. U3 can also shut down on overheating.
- [D6 and D7](https://www.st.com/resource/en/datasheet/esdcan01-2bly.pdf) suppress ESD. Their 25 V minimum breakdown leaves a 12 V wire fault unclamped. [TI §9.3.8](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=24) warns that tying RTN to ground disables internal reverse-polarity protection. D2 protects the supply input. Do not apply reversed sensor power or negative fault pulses.

1. Start with FALLBACK or isolate the buck on a FULL board by leaving F2 and R16 unpopulated. Test the analog path first. Check for solder bridges before applying power. Fit F2 for the buck tests and fit R16 only after the [dummy load checks](#full-supply-and-adc-checks). Always change links with power off and rails discharged. Leave R111 empty. Use current-limited power and a sensor simulator with independently adjustable signal and load. Use a floating, current-limited receiver simulator across J2.4 and J2.1. Measure the loaded contact voltage and current with isolated instrumentation. Keep J2.1 separate from board ground. Do not drive an attached sensor's output or backfeed the supply.
2. With the simulated branch drawing 10 mA and J2.3 at 5.00 V, sweep the table up and down slowly. Record the rising and falling thresholds, chatter and delays. Try a short valid pulse, a sustained valid input and a sudden pressure loss. Observe the actual contact.
3. Hold the pressure input at 1.30 V. Lower the simulated load through the current threshold. Separately test the U18 voltage limits with its sense path isolated on the fixture. Verify opening and delayed recovery for each condition. Keep battery voltage off the sensor and supervisor pins.
4. At simulated zero pressure, test R26 and R33 open individually. The other channel should veto each fault. With the sensor load still present, disconnect only the signal source. Expect the dividers to pull it low. Test the open wire with 22 kΩ and 2 kΩ to excitation separately. A false closure is a safety failure even when predicted by the model.
5. Repeat with the optional R111 test load on the simulator. The [DC calculation](../tools/verify.py) predicts rejection of the 22 kΩ case only. A 2 kΩ bridge or a stiff 2.50 V stuck output can still imitate healthy pressure. Confirm the real sensor can drive the extra load before considering R111.
6. Compare the real Bosch against a calibrated pressure reference on a bench fixture using the intended harness. Repeat hot, cold, at startup and during supply dips. Repeat on FULL with the MCU stopped and running and with display load changes. Log actual pressure, sensor-end voltage, branch current, both gates and loaded contact state together. Follow the [receiver and environmental test plan](#receiver-and-environment).

## Indicator checks

Use the [assembly guide](../order/README.md#led-placement-and-polarity) for polarity. The rail LEDs indicate voltage presence. Measure regulation at the indicated nets.

1. Before power, inspect U6.2, Q4.3, R123.2 and R124.1 for a solder bridge to ground. A direct short on OPTO_K bypasses both series gates. Verify R123 = 10 kΩ, R124 = 100 kΩ and D31 facing opposite to the greens. With current-limited power and a receiver simulator, check D27 after D2 and D28 after R1. At zero pressure D31 should light. With either Q1 or Q4 off, R123 pulls the optocoupler cathode high. R124 drives the Q2 gate through 100 kΩ. The board does not measure the isolated contact.
2. Scope OPTO_K, voltage across R7 and receiver current through the restart delay. With valid pressure, excitation and current, both series gates should conduct and D31 should go dark. Force each inhibit separately. Compare the receiver and red light again. Calculate U6 input current from differential voltage across R7 divided by the measured resistance. Compare loaded contact behavior when cold, hot and near dropout. A brief trip may be invisible by eye. Loss of 5 V also extinguishes D31.
3. On FULL, D29 should stay dark with R16 open. After the supply checks, fit R16 with power off and check D29. Follow the [first flash sequence](../../firmware/firmware.md#first-flash) with the sensor and OLED disconnected. D30 uses [PB5 on U4 pin 25](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=33). Use a low-speed push-pull output, initially low. High lights DBG. Keep it low during ADC noise characterization, then repeat with debug activity. No firmware is included.
4. Verify brightness and analog rail temperature with the LEDs fitted. Never infer pressure or cable continuity from LED state alone.

## FULL supply and ADC checks

**Test the OLED branch first without a panel.** Keep R38 open for the unloaded switch test, then refit it with power off. C15 is 10 µF. Monitor U10.5, J3.2 and switch current through power-up with the panel absent, simulated and attached. With a normal 12 V feed, verify that reset ends cleanly, PA8 behaves as expected, the rail settles once and no start cycles or unwanted contact pulses occur. Repeat hot and cold with reset held low and with an MCU reset mid-transfer. See [startup estimates](../order/rev-j.md).

**White OLED contrast test.** [Raystar page 11](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=11) gives 60 mA typical and 120 mA maximum at 3.0 V with half the pixels on. The 65 mA dummy-load step below only checks initial buck operation. After the supply checks, start with a blank screen at low contrast. Increase contrast in steps using the normal dashboard, a half-lit checkerboard and a brief full screen. Log contrast, lit pixels, peak and steady panel current, minimum J3.2 and MCU rail voltage, PA8, ADC shift and receiver state. Stop at current limiting, rail droop outside device ratings, reset or unexpected contact activity. Repeat at temperature before choosing a lower firmware limit with margin. PA8 alone cannot prove adequate headroom.

**Rev J has no independent 3.3 V cutoff.** Loss of feedback or a shorted high-side switch could damage C6 and the digital loads without tripping F2. Never open the feedback path under power or inject battery voltage into the digital rail.

1. With power off, verify F2 is fitted and check for shorts. Verify continuity from F2.2 to U16.5 and C40.2, C41.2 and C42.2. Confirm U16 orientation and [TPS560430X3FDBVR marking N3XF](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=26). Verify continuity from U16.3 to C46.2, C47.2, C6.2 and R16.1 against the [buck layout](buck-layout.md). Keep R16 open. Disconnect SWD, OLED and receiver. Verify R16.2, C21.2, C24.2 and U4.3 share +3V3. Check both capacitor returns to U4.4.
2. Use a current-limited fixture. Scope C46 and C6 at startup, shutdown and restart, first unloaded and then with a dummy load stepping from 12 to 65 mA at R16.1. Expect about 3.3 V steady state. Check peaks, ripple and temperatures. Verify R16.2 stays unpowered. Watch VIN at U16.5 and EN at U16.4 through a supply dip and record enable and disable voltages (7.38 V and 6.60 V nominal).
3. If the rail stays within load limits, power down, discharge and fit the 0 Ω R16 link. Scope R16.2, C21 and J3.2 with a short ground spring during simulated cranking, display startup and full-screen changes. Check for backfeed through U8, GPIO and SWD with digital power off. R16 now feeds the MCU, ADC, U8 and U10 on the same +3V3 rail.
4. With fixed inputs, log at least 1,024 ADC readings per channel with the display disconnected, powered off, static and updating. Use the [display shutdown sequence](../../firmware/firmware.md#display-and-faults) before disabling U10. Compare means, standard deviations, peak-to-peak ranges, missed conversions, ripple across C21 and temperature. Record the paired pressure result as well as the raw codes. Allow settling, pair pressure with excitation and sample during SPI quiet periods. For a quiet supply comparison, power down and remove R16 before feeding a current-limited 3.3 V source to R16.2. Restore the link with power off. Stop on any unexplained contact change, rail excursion outside device limits or repeated shutdown.
5. Check U8 select voltage through reset, brownout, SWD halt and normal operation. Compare loaded contact current with PB4 low and high, DBG static and toggling, and SPI idle and busy. Repeat a forced low-pressure trip with firmware stalled. Verify that the display fault input is never used as a power-good signal.

**Vehicle release remains on hold.** The two electrical paths share a single sensor and conductor. Neither can distinguish actual 5 bar from a sensor stuck at 2.50 V under the nominal supply. Bosch requires appropriate signal validation for safety-related applications.

## Receiver and environment

- Identify the original F1 switch and receiver from the vehicle's service data and actual markings. Measure rising and falling thresholds, bounce and timing on a calibrated fixture. Capture receiver bias and diagnostic pulses. Keep the warning intact during characterization. Never reduce engine oil pressure to test it.
- Use isolated probes so instrument grounds cannot bypass U6. Check actual contact current and terminal voltage under load, including during cranking, power loss and recovery. Reject any false closure, even a short pulse. Repeat on FULL with firmware stopped and running.
- Measure harness feed and return drops separately. Check cold start, hot restart and recovery after short pulses. Compare healthy and unplugged sensor currents across temperature. Check U1 for reverse differential during power loss.
- Test both builds in the intended enclosure within component ratings. Include maximum display load on FULL. Stop on overheating. Resolve grade and protection gaps before wider testing. Have an equipped lab select the vehicle transient and EMC tests. Keep fault injection on the fixture.
