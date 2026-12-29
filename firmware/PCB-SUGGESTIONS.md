# PCB suggestions · Bench Rev J · OIL LINK rev.1.0.1

**29 December 2026 · engineering proposals only.** Keep Rev J as the
first electrical baseline. One documentation correction is ready. Three
component options need evidence before adoption. No board measurements,
CAD edits, supplier updates or purchasing decisions have been made.

## 1. Correct D20's datasheet field on the next schematic edit

[Sheet 02](../pcb/02-bosch-and-harness.kicad_sch) and the live KiCad XML
export identify D20 as BAV21W-7-F but its Datasheet property opens an
[MMBT5401 transistor](https://www.diodes.com/assets/Datasheets/ds30057.pdf).
Use [Diodes Incorporated BAV19W–BAV21W, DS12024](https://www.diodes.com/datasheet/download/BAV19W-BAV21W.pdf)
instead. The [FULL](../pcb/order/FULL-BOM.csv) and
[FALLBACK](../pcb/order/FALLBACK-BOM.csv) BOMs agree on BAV21W-7-F.
Keep D20's part, polarity, SOD-123 footprint and R71 connection. Verify
the link in the new netlist and confirm unchanged pin sets, placement,
BOMs and copper. This correction alone needs no board respin.

## 2. Compare C9 with 220 nF on the isolated fixture

**Keep 470 nF for the baseline.** On [sheet 04](../pcb/04-mcu-and-adc.kicad_sch),
R54 ∥ R3 with C9 responds in 2.350 ms per time constant. R72 ∥ R73
with C34 takes 1.200 ms. For the [excitation step](ELECTRICAL.md), a
true 1.84 bar can trigger LOW in 398 of 2,000 start phases at zero sensor
delay. These are calculated cases. There is no evidence yet of a 400 mV
edge at J2 on a real board.

- The fitted [Murata C9](https://www.mouser.com/datasheet/2/281/1/GRM188R71E474KA12_01A-1985905.pdf#page=1)
  and [Samsung C34](https://www1.futureelectronics.com/doc/Samsung%20Electro-Mechanics/CL05B104KB54PNC.pdf#page=1)
  have ±10% nominal capacitance tolerance. Combining with ±1% resistors
  gives 2.094–2.611 ms and 1.069–1.333 ms respectively. These ranges
  exclude DC bias, temperature, aging, sensor impedance and ADC loading.
- Trying **C9 alone** at 220 nF gives 1.100 ms. Use a compatible 0603
  X7R part rated at least 25 V for a fixture comparison. The pressure
  pole rises from about 68 Hz to 145 Hz. This admits more noise. The
  zero-delay crossing count falls to zero, but at just 0.4 ms imposed
  delay 126 phases still trigger LOW. Keep C11 and C16 at 470 nF.
- The alternative 200 nF C34 model gives 2.400 ms but slows detection
  of an invalid excitation. It is a virtual comparison only. Doubling
  R72 and R73 instead takes the source path to 24 + 33 = 57 kΩ before
  U8, above the [ST 50 kΩ comparison limit](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=80).
  Keep these resistance values.

**Decision test.** First measure J2.3 ripple, J2.2 tracking and C9/C34
response on the fitted board. Compare PA0/PA6 and the latest SWD values
to the scope under steady input, supply changes, genuine pressure steps
and display activity. Use the [current-limited, isolated setup](../pcb/docs/bench-checks.md)
and qualified simulators with the real sensor disconnected during signal
injection. Avoid driving a powered rail against its regulator. Include
the actual harness and sensor in a separate controlled test. Record
instrument, loading, rail limits, stimulus slew and time skew externally.

Only propose a BOM change if nuisance entries are reproduced, the trial
reduces them over measured conditions, pressure drops still warn promptly
and noise and settling pass the existing bench checks. Both variants fit
C9 and C34. The comparator filters are separate but share sensor nodes.
Recheck the analog switch with U4 running, halted and unpowered on FULL
and without digital circuitry on FALLBACK. A voltage that mimics a valid
pressure can still fool both paths.

## 3. Price tighter dividers only if measured calibration is insufficient

The four [pressure divider resistors](CALIBRATION.md#why-measure-both-dividers)
have ±1% initial tolerance. At 1.80 bar, sweeping all 16 corners of the
documented divider equation gives 1.7336–1.8678 bar. Repeating with ±0.1%
gives 1.7933–1.8067 bar before ADC and sensor errors. If interchangeability
without individual calibration matters, evaluate R54/R3 and R72/R73
together at 0.1%, keeping values, footprints, power, working voltage and
temperature ratings. Verify tracking over temperature and repeat the
[pressure tests](PRESSURE.md). Tighter parts cannot remove sensor offset
or harness losses. The existing firmware supports measured gain correction.

**Retain R4 at 4.7 kΩ.** The [NTC study](NTC.md) shows that the return
drop can dominate the hot-end error. Measure loaded U13 and the sensor
return first. Lowering R4 also loads the shared clamp and watchdog
reference. Keep this reference independent of digital power.

## 4. OLED current limit

**Keep R48 at 10 kΩ on the first FULL board.** The white panel could
reach U10's current limit during a repeated full-screen warning. If the
display cannot both stay readable and pass the checks below, first try
a lower contrast or the edge pulse. Consider a different R48 only after
measuring the panel and reviewing fault protection. Leave U10 in circuit.
FALLBACK has no display branch.

[Sheet 05](../pcb/05-spi-oled.kicad_sch), the live Rev J netlist and
[board](../pcb/OIL-LINK.kicad_pcb) put U10.2 on the same +3V3 after R16
as U4 and U8. U10.4 uses R48 (1%) with R49 unpopulated. U10.5 feeds
C29, then R38 (0 Ω) feeds J3.2 and C14 + C15 (nominal 10.1 µF).

- The [white Raystar module, pages 11–12](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=11)
  specifies **60 mA typical, 120 mA maximum at 3.0 V and 50% lit**.
  The example initialization uses contrast `0x7F`. Both firmware modes
  start at `0x08`. Lower contrast reduces segment current. Neither that
  register nor a pixel count gives a supply-current curve at 3.3 V.
- For U10 (TPS22950CQDDCRQ1), [TI equation 1](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=12)
  gives `1.18 × 10^(-1.072) A`, about **100 mA typical** with 10 kΩ.
  The [electrical characteristics](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=5)
  give no minimum or maximum at this resistor. The resistor tolerance
  alone cannot bound the switch current.
- The [divider-free dashboard](sim/README.md#compare-warning-styles)
  at 1.1 bar and 120 °C alternates 240 ms at 75.9% lit with 260 ms at
  24.1% lit. The cycle average is 49.0% at those fixed readings. With
  pressure ERR at 1 °C the bright phase reaches **86.5% lit**. Measure
  both the peak and the sustained load during a long fault. Even a
  hypothetical 20 mA shortfall would discharge an ideal 10.1 µF from
  3.3 to 2.8 V in about 0.25 ms by `C × ΔV / ΔI`. The real load and
  effective capacitance vary. These capacitors cannot be relied on to
  carry a 240 ms pulse.

[TI §8.3.1 and Table 8-1](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=11)
allow the output voltage to sag under current limiting while FLT remains
high impedance. The panel could dim, flicker, blank or lose controller
state with PA8 still high. A drop on the shared rail could disturb ADC
readings or reset U4. Firmware cannot read J3.2 or confirm the image.
If PA8 is seen low or SPI times out, the firmware disables the panel
until reset and keeps sampling while the MCU supply remains valid.

### Bench decision

1. Follow the [isolated supply and ADC checks](../pcb/docs/bench-checks.md#full-supply-and-adc-checks)
   with a current-limited source and simulated receiver. Leave the vehicle
   disconnected. Finish R16 and R38 tests, unloaded startup and dummy
   loading before connecting the module with power off.
2. Start with `bench` without the panel, then `corners` with it connected.
   Next try `dashboard-edge` at fixed normal readings. Check the first
   edge pulses before trying `dashboard`. Start that test with valid
   nominal sensor inputs since missing sensors can cause continuous ERR
   flashes immediately. Keep contrast low. Avoid breakpoints during pulses.
3. Scope U10.5, J3.2, C21 and PA8 alongside OLED current. Check the first
   LOW + HOT pulse, then a sustained warning and sensor faults if stable.
   Record peak and steady current, minimum voltages, ADC noise, resets,
   temperature and loaded receiver state. Stop at limiting, flicker,
   loss of rail margin (including J3.2 approaching the 2.8 V module
   minimum), unexpected contact activity or any reset. Repeat under the
   intended supply and temperature extremes before selecting contrast.
4. If full flash still limits at usable brightness, retain the lower-load
   image for testing. Size any proposed R48 against measured peak demand
   with margin for variation. Recheck U16, wiring, startup, temperature
   rise and short-circuit protection before changing it. Repeat the
   isolated pressure trip and ADC checks after any change.

## Substitution checks

For any later substitution, check common-path grade, pack size, availability
and the [400 zł delivered cap for one FULL](../pcb/order/budget-2026-12-28.md).
No prices or stock were assumed. Follow the [PCB release checks](../pcb/AGENTS.md)
for both variants and get owner approval before any supplier update.
