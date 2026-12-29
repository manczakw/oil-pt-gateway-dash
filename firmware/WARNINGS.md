# OIL LINK v0.8.1 · BGB display advisories

**29 December 2026 · FULL Rev J · bench settings only**

The target is the Audi A4 B7 2.0 TFSI BGB. The display gives an early
indication of falling pressure or rising oil temperature. No BGB-specific
engine life curve was found. These settings cannot establish adequate
lubrication, predict oil life or replace the original warning system.
U4 cannot read RPM, load, the isolated contact or the hardware decision.
The [independent nominal 1.396 bar circuit](../pcb/README.md) is unchanged.

## What the pressure data support

The [A4 engine table](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/technical_data/technical_data/engine_data/)
includes BGB. The [oil pressure procedure in that manual](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/engine_lubrication/oil_filter_bracket_exploded_view/checking_oil_pressure_and_oil_pressure_switch/)
uses the F1 port on the oil filter bracket. It checks correct oil level and a
warmed engine. The nominal 1.4 bar switch closes at 1.2–1.6 bar on rising
pressure. The gauge check specifies **2.7–4.5 bar at 2,000 rpm and 80 °C**.
That page gives no idle minimum or falling switch threshold. Verify the
car's actual switch, receiver, part number and service information.

**LOW at or below 1.80 bar** gives a nominal 0.20 bar margin above the
upper switch test value. This margin is a design choice. It does not
guarantee advance notice. The [Bosch sensor](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=1)
alone specifies ±1.2% of full scale (±0.12 bar) at 0–100 °C. Do not extend
that figure to hotter oil. Divider error, harness drop, ground offset,
sampling delay and the hardware's falling trip point also matter.
The [divider analysis](CALIBRATION.md#why-measure-both-dividers) predicts
1.734–1.868 bar at a true 1.80 bar from resistor tolerance alone.
See the [combined error study](PRESSURE.md) for examples of missed LOW
and the [excitation step](ELECTRICAL.md) for a false LOW at 1.84 bar.

[Bearing oil flow experiments](https://www.tytlabs.co.jp/en/english/review/rev383epdf/e383_044suzuki.pdf)
show why supply pressure alone cannot characterize oil delivery through
a rotating crankshaft. A fixed advisory can appear at hot idle and miss
inadequate pressure at higher speed. **For example, 2.3 bar at 2,000 rpm
and 80 °C is below the workshop range and would show no LOW.** Applying
2.7 bar at every speed would also misapply the workshop test.

## What the temperature data support

[Audi bulletin 2054893/4, page 2](https://static.nhtsa.gov/odi/tsbs/2021/MC-10188548-0001.pdf#page=2)
quotes an 80–120 °C operating range for later **3.0 TFSI** applications.
That provides context only. A [laboratory study of oil ageing](https://www.mdpi.com/2075-4442/3/1/54)
found different stability and additive changes for two lubricants during
prolonged exposure at 120 °C. Formulation, temperature and duration matter.
The study establishes no universal damage temperature.

**HOT at or above 115 °C** gives a provisional 5 °C advance indication
relative to that 120 °C reference. The [PST-F 1 NTC](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=2)
takes 9 seconds for a 10–90% response in Bosch's 20–100 °C oil step.
Oil at the F1 port can differ from sump or bearing temperatures. No fixed
temperature margin compensates for that lag. Compare the installed sensor
against a known reference and establish a baseline for the actual oil
and engine before interpreting a brief excursion or sustained heat.

The [NTC study](NTC.md) and the simulator's **Harness losses** case
show a separate limitation. A 9 mV return rise and 0.6 Ω lead can
make 120 °C appear as 114 °C. HOT may never enter in that case.
Measure the loaded return and reference before interpreting the advisory.

## Display behavior

The [monitor](src/monitor.c) receives a [burst](src/burst.h) every 20 ms.
The four independently checked conversions have 0.01 bar and 0.1 °C
numerical resolution. LOW checks minimum pressure, HOT checks maximum
temperature and each row needs four valid readings. Thresholds live in
[monitor.h](src/monitor.h). The following timings are software choices.

- Seed each digit from the first valid reading. During normal operation
  advance pressure by one quarter of the remaining difference per scan
  and temperature by one sixteenth. Change the last digit after moving
  0.7 of one displayed step. A fall of at least 0.30 bar below the filtered
  pressure or a rise of at least 2 °C into or within HOT bypasses smoothing
  and requests an urgent redraw. Warning transitions and fresh starts
  also reseed the digits. Use the crossing value when the mean would hide
  it. A warning can therefore show a different value from the mean on SWD.
- Show LOW immediately even at key-on zero. A LOW can start a pulse after
  the pressure row has been normal once. LOW clears after 500 ms at or
  above 2.00 bar. HOT clears after 500 ms at or below 110 °C. A badge can
  therefore remain while the number is already recovering.
- On invalid data, replace the affected value with dashes and ERR at once.
  Discard the filter value. Ordinary recovery requires 400 ms of valid
  bursts. A valid LOW or HOT can resume immediately once. If that channel
  fails again before 400 ms of stable operation, keep ERR until 400 ms
  of uninterrupted valid bursts. This prevents a loose plug alternating
  digits and dashes at 25 Hz. A gap of 40 ms or more restarts filters
  and qualification timers.
- Flag a temperature change of at least 10 °C between adjacent bursts, or
  that much spread within a burst, in `bench.view.temperature_step`. A
  downward step or excessive spread gives ERR unless the burst has a valid
  HOT reading. A rise alone never vetoes the measurement. See the
  [thermal assumptions](RELIABILITY.md#intermittent-signals).
- The dashboard reverses the complete image for 240 ms, restores normal
  polarity for 260 ms and repeats at **2 Hz** while LOW after arming,
  HOT or ERR remains active. Both rows share one clock. Adding or removing
  a single warning preserves the phase while another qualifies. The
  last clear restores normal polarity on that scan. A quick re-entry
  shows the label immediately and waits until at least 500 ms after the
  previous pulse started before flashing again.
- The 20-pixel digits, units and bars continue updating through each
  inversion. The alternative `dashboard-edge` lights the outer edges
  and inverts the labels on the same schedule. A key-on LOW by itself
  stays steady. HOT or ERR can still flash at startup.

The [layout checks](tests/test_large.c) find at most 7,083 of 8,192
pixels lit during a full pulse and 3,204 in edge mode. Check [current,
rail stability and temperature](PCB-SUGGESTIONS.md#4-oled-current-limit)
under a sustained fault. The [W3C flash guidance](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)
is a general web reference only. Driver distraction, glare, reading
distance and actual optical output remain untested. Use the simulator
or an isolated bench fixture for evaluation.

## Checks on the assembled board

Use the [isolated bench procedure](../pcb/docs/bench-checks.md) with a
current-limited supply. Keep the vehicle disconnected. Use a simulator
with the real sensor unplugged. At 5.00 V excitation, step J2.2 from
2.50 V to 1.18 V (1.7 bar) and back to 1.34 V (2.1 bar). Verify LOW
appears and clears. Repeat with the pressure voltage scaled for 4.80
and 5.20 V excitation. Compare both J2 and the far end of the harness.

Substitute 186.6 Ω, 113.3 Ω and 244 Ω for the NTC at J2.5 to J2.6
(100, 120 and 90 °C). Verify HOT and recovery while sweeping pressure.
Test open circuits, loss of excitation, PA1, both warning polarities,
OLED supply current and watchdog restart. Verify the independent low
pressure trip with U4 halted. No vehicle or production approval follows
from these checks.
