> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-17 · Proposed independent pressure watchdog

**26 December 2026 · Bench design proposal against `e889c5f`** · [Fault review](SCHEM-17-review.md) · [Calculation script](SCHEM-17-watchdog.py) · Current schematic[^source-1]

**Recommendation.** Keep the three existing voltage comparisons, add a sensor current check on the fourth comparator, and time the release of all four together. Retain the direct comparator inhibit. The whole decision runs from the board's 5 V rail. The MCU has no direct command to close the switch. Its measurement paths still require fault testing. No design files, order files or pressure thresholds have changed.

The [Bosch sensor](https://www.bosch-motorsport.com/content/downloads/Raceparts/Resources/pdf/Data%20sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) can be unplugged while the board still supplies a valid 5 V at J2. A wire bridge can then create a believable pressure voltage. Checking the current gives independent evidence of a connected load. It cannot prove the pressure itself.

## Proposed wiring

```text
5 V ── 1 Ω ── U3 sensor eFuse ── R37 ── J2/1 ── Bosch sensor

INA180A4 across 1 Ω ── ÷2 ── U5D   sufficient current ──┐
                             U5A   pressure above trip ─┤
                             U5B   pressure below max ──┼── RAW_OK ── U14 /MR
                             U5C   supply below max ────┘      └────── Q4 gate
J2/1 ── R74/R75 ── U14 SENSE
                   U14 /RESET ── R42 ── WATCHDOG_GATE ── Q1 gate

5 V ── R7 ── U6 LED ── Q4 ── Q1 ── GND
```

1. **Check sensor load.** Put a 1 Ω ±1% shunt exclusively in the 5 V feed to U3, ahead of the eFuse and away from the raw harness. Feed U3's input bypass, enable pull-up and UV/OV ladder from the downstream side. Leave the MCU, OLED, watchdog supply and the monitor's own VCC upstream. Use separate sense traces from the shunt ends to [INA180A4](https://www.ti.com/lit/ds/symlink/ina180.pdf) IN+ upstream and IN− downstream. Bypass the amplifier with 100 nF. Leave the sensor ground intact.
2. **Use spare U5D.** Remove its present input ties and output no-connect. Feed pin 11 (+) from the amplifier via a 10 kΩ / 10 kΩ divider. Feed pin 10 (−) from the 2.5 V reference via 100 kΩ / 20 kΩ. Pin 13 pulls low on insufficient current. The half-scale divider keeps the comparator input near or below 2.5 V when the amplifier saturates on overload. Check common-mode range during power ramps.
3. **Delay closure.** Move the gate ends of R61, R62 and R63 onto a new comparator-only node, `RAW_OK`. Join U5D pin 13, a 10 kΩ pull-up to 5 V and a 100 kΩ pull-down. Disconnect U14 pin 3 from 5 V and drive it from `RAW_OK`. Preserve SENSE, C38, R42, R14, R82 and Q1. Keep the two nets distinct. Connecting RESET back to MR can hold the system in reset.
4. **Preserve direct inhibit.** Add a second [2N7002NXAKR](https://assets.nexperia.com/documents/data-sheet/2N7002NXAK.pdf) in series with Q1 in the optocoupler LED return. Q4 drain goes to U6 pin 2, source to Q1 drain, gate to `RAW_OK`. Q1 source stays grounded. Any comparator can interrupt LED current even if the timer output stays released. U14 independently prevents activation on undervoltage and during qualification. Check hot off-state leakage, drive and actual loaded contact voltage. D22 follows the timer gate and cannot prove contact state.
5. **Limit MCU backfeed.** Trial 33 kΩ at R35, R44, R47 and R53 using the existing R6/R76 part. This limits DC injection from a GPIO forced to 3.6 V to about 110 µA per branch for a 0 V node. The [analog switch](https://www.ti.com/lit/ds/symlink/tmux1511.pdf) is bidirectional. The resistors limit fault current but provide no galvanic isolation. The highest nominal ADC source resistance is about 47.7 kΩ with an open NTC. Start with 160.5 sampling cycles at 35 MHz for 12-bit conversion ([ST table 60](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf)). Check ADC error, leakage, first-sample settling and shared clamp voltage with U8 enabled and disabled.

## Quantitative checks

- **Current.** The 200 V/V gain, 1 Ω shunt and half divider give 100 mV/mA at U5D. The 416.7 mV reference sets **4.17 mA nominal**. Estimated idle branch current at 5 V is 1.03 mA, or 1.18 mA with a 22 kΩ bridge. These include the input ladder, sensor dividers, LED allowance, [U3](https://www.ti.com/lit/ds/symlink/tps2662.pdf) and monitor input bias. The 343 µA U3 and 80 µA bias figures are illustrative data-sheet values under specified conditions. Measure both at the actual rail. The NTC bias comes from a different branch.
- **Uncertainty.** Sweeping ±1% resistors and amplifier gain, ±21 mV reference error, ±6.6 mV comparator error including bias, and ±1.1 mV amplifier input error gives **2.79–5.58 mA**. The amplifier allowance includes 0.5 mV offset, about 0.45 mV for 12-to-5 V common-mode change at 84 dB, 0.10 mV drift and rounding. This sensitivity calculation omits unbounded leakage, resistor drift, shunt layout error and transients. The [LM2901B-Q1](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf) offset spec starts at 5 V. Test the actual low rail.
- **Decision criterion.** At every tested corner the highest unloaded/fault current must stay below the lowest trip, and the lowest healthy current must exceed the highest trip with noise margin. Bosch lists 12.5 mA without a guaranteed minimum. Measure first. At 12.5 mA through 1 Ω the drop is 12.5 mV, plus the drop from other branch loads. Recheck the existing U14 recovery deficit, U3 hysteresis and actual voltage at the far sensor before choosing the shunt.
- **Timing.** [TPS3890 §§7.5–7.6 and 8.3](https://www.ti.com/lit/ds/symlink/tps3890.pdf) delays release until MR and SENSE are valid. C38 at 18 nF gives **19.28 ms** nominal from a discharged capacitor. The first-pass 14.85–27.12 ms range uses ±5% initial capacitance, the specified CT thresholds and currents, and 25 µs nominal fixed delay. Check effective capacitance, incomplete discharge and retriggering. A qualifying MR low asserts RESET with 250 ns typical IC delay. Neither that delay nor the Q4 path specifies the time from the actual pressure change to contact opening.
- **Logic.** At 5 V the raw pull network gives about 4.55 V unloaded versus 3.5 V required high. One active comparator sinks about 0.5 mA. The specified 0.55 V comparator low at the data-sheet test conditions is below the 1.25 V MR low limit. Verify the levels close to the trip thresholds, especially during startup.

## What this covers

| Simulated or calculated case | Expected behavior to verify |
|---|---|
| Sensor unplugged, J2/3 shorted to J2/4, or 22 kΩ from J2/1 to J2/3 | Pressure can still look valid. Low branch current should keep U5D asserted after capacitors settle. Test power-up with each bridge already present. |
| Open pressure wire plus PA0 driven high | At 3.6 V, 33 kΩ at R35 gives about **0.581 V** at J2/3 versus the nominal **1.053 V** trip. Check hot clamp leakage. |
| Abrupt zero-bar to excitation short and back | Calculated valid-window crossings of 1.82 and 1.51 ms should not qualify after reset. Check slow ramps separately. |
| Powered sensor with only its signal conductor broken, other wiring supplying a believable voltage | **Still hazardous.** Sensor current can pass. A short that draws enough extra current, an output stuck in range or a powered load replacing the sensor can also pass. |

**Cheapest passive experiment.** On a bench fixture, put two 4.7 kΩ parts from the planned R4 pack in parallel from J2/3 to ground. Including the existing dividers, the load becomes 2.00 kΩ. This reduces the unplugged NTC bridge to 0.746 V and the 22 kΩ bridge to 0.416 V. However a 2 kΩ bridge to excitation gives **2.50 V**, still accepted. The sensor must drive 2.25 mA at 4.5 V. Bosch does not specify a guaranteed load for this test. Check accuracy, fault power and response before considering a permanent load. A fixed pull-down alone just changes which bridges are dangerous.

**If the sensor stays powered.** A follow-up bench test can compare the pressure voltage before and after switching a 22 kΩ load to ground. With a broken signal lead the 22 kΩ excitation bridge falls from 1.887 to 1.370 V. The NTC bridge falls from 1.848 to 1.596 V. Both still pass the pressure window. A hardware implementation would have to detect the voltage change, verify that the test actually ran and never disturb a valid threshold crossing. First measure the real sensor response under the same load. A low-impedance stuck output can still imitate real pressure.

**Release condition.** Verify the [existing bench matrix](SCHEM-17-review.md#bench-sequence) with loaded J2/5–6, a pressure reference, actual cable, all MCU power states, forced GPIO faults and cranking. Include independent tests of the broken pressure wire with the sensor still powered, including the 2 kΩ example. If a credible in-range failure can mask low oil pressure, retain an independent physical pressure switch or second sensing channel. Keep the OEM warning functional throughout development.

## Two-board cost snapshot

The current LCSC list[^source-2] stays unchanged. On 26 December, [INA180A4 C188337](https://www.lcsc.com/product-detail/C188337.html) listed 17,495 pieces, minimum 5 × $0.1959. [1 Ω C22936](https://www.lcsc.com/product-detail/C22936.html) listed 4,600, minimum 100 × $0.0029. The added packs cost **$1.2695**. The proposed ADC changes remove the sole 330 Ω pack ($0.10). The net change is **+$1.17 for both boards** or about $0.24 per board in fitted parts at these unit prices. The remaining items fit existing pack quantities. The proposed total is **$69.25** for components and gateway plugs before freight and tax. This excludes wire and splices.

Run `python3 docs/SCHEM-17-watchdog.py` from the repository root to reproduce the first-pass screens. The script uses fixed design values, ideal sources and resistors for the pressure cases. The script does not model semiconductor clamping, comparator dynamics or the car.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_sch`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-2-2026-12-26.csv`
