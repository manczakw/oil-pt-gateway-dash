> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# Oil pressure gateway — conversation handoff

Updated: 8 November 2026 (Europe/Warsaw).

## Read first

This handoff records the original parts selection and the first editable KiCad draft. That draft was unverified and unsuitable for manufacture or vehicle use.

Distinguish selected component MPNs from proposed protection circuits and from newer draft-only resistor values. Neither stock checks nor parser checks establish a working automotive design.

## User objective and preferences

- Build an oil pressure/temperature gateway PCB for installation inside a car.
- Read a Bosch combined sensor, display readings on an SPI OLED, and emulate the original oil-pressure switch through an optocoupler.
- Vehicles: Audi A4 B7 2.0 TFSI and Audi S4 B8.5 3.0 TFSI. User describes both as Bosch ECUs. Actual receiving module and switch arrangement remain unverified.
- Five boards, manufactured and assembled by JLCPCB. Source components through LCSC/JLCPCB.
- Affordable parts, physically available for this small build. Polish delivery mattered initially; JLC sourcing became the governing requirement.
- Minimum target +85°C operating ambient, preferably automotive +125°C. Several selected parts do not meet +125°C, and the OLED misses even +85°C.
- Consider vibration, connector locking, PCB support and harness strain relief.
- User requested STM32, smaller Molex family, specifically Micro-Lock; horizontal SMT single-row 2-pin and 6-pin connectors.
- User rejected earlier inaccurate DigiKey listings and an NRND regulator. Do not repeat unsupported availability or lifecycle claims.
- The first design pass covered the block diagram, parts list, protection research and KiCad schematic.

## Selected core BOM

| Component | Exact MPN | LCSC code | Purpose and limitations |
|---|---|---|---|
| MCU | STM32G031G8U3 | C5270181 | UFQFPN28 4 × 4 mm; two ADC inputs and SPI; industrial −40…+125°C, not AEC-qualified |
| 2-pin connector | Molex 505567-0271 | C5197296 | Micro-Lock Plus 1.25 mm, horizontal/right-angle single-row SMT, latch and retention tabs, +105°C |
| 6-pin connector | Molex 505567-0671 | C585388 | Same family and mounting, +105°C |
| 5 V LDO | NCV4274CDT50RKG | C603928 | Automotive 400 mA, DPAK, 40 V input operating limit; internal 5 V rail |
| 3.3 V LDO | NCV4274CDT33RKG | C603927 | Automotive 400 mA, DPAK; feeds MCU/OLED from internal 5 V |
| Comparator | TLV7031QDCKRQ1 | C3658630 | Automotive SC70-5, push-pull, internal approximately 6.5 mV hysteresis; threshold and control role undecided |
| Optocoupler | VOMA617A-3X001T | C194679 | Vishay SOP4, AEC-Q102; +110°C ambient maximum; switch emulation |
| External sensor | Bosch 026154401F | Not selected for JLC assembly | PST-F1 combined pressure/temperature sensor |
| External display | Raystar REA012864AEYAP3N00000 | Not selected for JLC assembly | 1.54-inch 128 × 64 yellow OLED, CH1116, seven-pin SPI; +80°C operating maximum |

The OLED is not a backlit LCD. Its +85°C storage rating must not be confused with its +80°C operating limit.

### Regulator selection history

- Rejected **NCV4274ADT50RKG**, C233416: older A-series part was NRND. Do not silently substitute it for the C-series.
- Latest selected pair is **NCV4274CDT50RKG + NCV4274CDT33RKG**.
- Last recorded JLC orderable quantities: 55 for the 5 V part, 7,048 for the 3.3 V part. Small-quantity prices approximately $1.5668 and $0.6264 respectively; about $2.19/set before assembly/tax.
- Prior more expensive TI candidates: TPS7B8750QKVURQ1 C2870131 and TPS7B8233QKVURQ1 C2877359; approximately $2.3682 and $2.1065, orderable 18 and 61 at that check. These were not the final economical selection.
- C-series active status was supported by distributor listings; direct manufacturer lifecycle page verification was incomplete. Recheck before BOM release.

## Proposed protection BOM

These were proposed as affordable automotive components, not presented as a validated complete protection solution. JLC live “Available Order Qty” was checked on 8 November 2026. Stock is historical and not reserved. Prices USD, small quantity, excluding assembly, tax and shipping.

| Function | Exact part / manufacturer | LCSC code | Orderable quantity | Unit price |
|---|---|---|---:|---:|
| Main input TVS | Liown SM8S24CA | C2990549 | 717 | $1.3836 |
| Reverse-battery series diode | ST STPS1H100AY | C181833 | 4,175 | $0.1837 |
| Protected sensor supply | Infineon TLE4250-2G | C976300 | 1,903 | $0.6035 |
| Signal clamp diodes, two per board | Nexperia BAT54S-QR | C7507573 | 25,023 | $0.0560 each |
| Separate clamp-current sink | TI TL431AQDBZRQ1 | C97741 | 4,005 | $0.2372 |
| Isolated switch-output TVS | Bourns SMBJ24A-Q | C3715014 | 2,027 | $0.3533 |

Total protection semiconductors: approximately $2.87/board or $14.37/five boards, excluding passives, fuse and any further required fault-disconnect circuitry.

- Liown SM8S24CA: bidirectional 24 V standoff, DO-218AB; 38.9 V rated clamp at 170 A, 6.6 kW at 10/1000 µs; manufacturer specifies AEC-Q101 qualification. Junction maximum +150°C.
- STPS1H100AY: 100 V, 1 A Schottky, SMA; AEC-Q101, junction to +175°C.
- TLE4250-2G: automotive 50 mA tracking regulator, SCT595-5; orderable manufacturer code TLE42502GHTSA1; manufacturer lists active and preferred. Output protected against shorts to ground/supply; junction to +150°C.
- BAT54S-QR: dual series Schottky, SOT-23, AEC-Q101, 30 V reverse rating.
- TL431AQDBZRQ1: automotive Grade 1 shunt regulator, SOT-23, +125°C ambient. Use to absorb fault current into a separately designed clamp node.
- SMBJ24A-Q: unidirectional 24 V standoff, SMB; manufacturer specifies AEC-Q101 compliance. Positive transient clamp and forward reverse-voltage clamp on the isolated output.
- Rejected stock alternatives: Bourns SMBJ24CA-Q C1974130 had only one in stock; SMAJ24CA-Q C1973119 had zero. Neither was accepted for the five-board build.
- Nexperia PESD1CAN was found “Not for Design In”; not selected.

## Intended architecture

```text
Car fusebox
  -> dedicated branch fuse
  -> 2-pin power connector
  -> input node with bidirectional SM8S24CA to power ground
  -> series STPS1H100AY
  -> input filter resistor/capacitors
  -> protected battery rail
       -> NCV4274C 5 V -> NCV4274C 3.3 V -> MCU and OLED
       -> TLE4250-2G -> dedicated Bosch sensor supply
          (tracker reference comes from internal 5 V rail)

Bosch pressure + temperature
  -> scaling/excitation, RC filters, clamps and powered-off fault protection TBD
  -> two STM32 ADC inputs

STM32 SPI -> OLED
Pressure comparator + MCU -> warning/switch control architecture TBD
  -> optocoupler LED drive TBD
  -> isolated transistor with TVS and current limiting TBD
  -> vehicle oil-switch input and separate vehicle return
```

Placing the main bidirectional TVS upstream of the series diode keeps its principal surge current out of that small diode. It also avoids a unidirectional TVS crowbarring an ordinary reversed battery before the series diode.

Proposed six-pin allocation: sensor 5 V, sensor ground, pressure, temperature, vehicle switch signal, vehicle switch return. Display needs a separate connector, not yet selected. Add SWD programming/debug pads.

Optocoupler output return remains separate from PCB ground in the layout. Overall vehicle grounding may join them externally; this is not a claim of whole-system galvanic isolation.

## Sensor, display and current budget

- Bosch sensor: 5 V supply, approximately 12.5 mA, pressure output approximately 0.5–4.5 V.
- Temperature is NTC: approximately 2,480 Ω at 20°C, 186.6 Ω at 100°C, 58.1 Ω at 150°C. Bosch suggests approximately 4.6 kΩ pull-up. Excitation rail and protection must be designed together.
- Example temperature pull-up consumption near 3.3 V/4.6 kΩ is up to approximately 0.72 mA.
- OLED: reported 25 mA typical, 50 mA maximum at 3 V and 50% pixels; using this for 3.3 V budgeting is approximate. It is not a verified worst-case full-screen maximum.
- MCU: 10 mA design allowance was used; approximately 5.2 mA typical core figure at 64 MHz was discussed. GPIO loads are additional.
- Optocoupler LED allowance approximately 5 mA; an earlier logic pull-up allowance approximately 0.33 mA. Comparator about 0.4 µA typical.
- Earlier provisional system totals were approximately 54 mA typical and 79–80 mA budget. Recalculate including final regulator ground current, OLED load and final output driver.
- VOMA617A: 80 V collector rating, 7 V reverse emitter-collector rating, 50 mA absolute maximum collector current. CTR bin 100–200% at 5 mA/25°C does not establish saturated sink current over temperature. LED current also derates with temperature.
- Sensor assumed dedicated to this board. User did not explicitly confirm that it is not shared with an existing ECU. The draft does not support shared ECU sensor wiring.

## Engineering issues that must remain visible

### Automotive power

1. Nominal 12–14.4 V is not the automotive transient envelope. Consider reverse battery, jump start, cranking, positive/negative pulses and load dump.
2. SM8S24CA’s 38.9 V clamp rating leaves little margin to the regulators’ 40 V operating limit / approximately 45 V absolute limit. Check exact device ratings, hot clamp, current, layout overshoot and source impedance. Do not claim coordination from the 24 V label alone.
3. A 6.6 kW 10/1000 µs rating does not prove survival of a much longer load-dump pulse. Manufacturer test claims require their stated conditions and application notes.
4. Fuse protects harness and failed TVS; it does not reliably protect semiconductors from fast overload. Fuse and wiring rating not selected.
5. Input filter resistor of 2.2–4.7 Ω was discussed only as a starting range. At 80 mA, 4.7 Ω drops about 0.38 V and dissipates 0.03 W normally. Pulse energy rating must be checked separately. The KiCad draft intentionally leaves this value open.
6. 24 V jump-start thermal survival remains unresolved.

### Thermal design and capacitor stability

- Original first-LDO estimate: (14.4−5) × 0.080 = 0.752 W, plus ground-current losses. The dedicated sensor tracker changes this distribution.
- NCV4274C datasheet example thermal resistance approximately 72.5°C/W on a 300 mm², single-sided 1 oz reference board; case figure approximately 5.8°C/W. These are not universal board values.
- At 85°C ambient, 0.752 W and 72.5°C/W imply roughly 140°C junction before further losses. Earlier goal around 40°C/W would need real copper/vias/layout verification.
- Draft illustration with 66 mA main load: approximately 0.620 W at 14.4 V, 1.254 W at 24 V, before series drops and regulator ground current. Tracker at 13.6 mA: approximately 0.128 W and 0.258 W.
- +150°C junction limit does not mean guaranteed +125°C ambient operation.
- NCV4274C output stability depends on capacitance and ESR. Datasheet examples include 22 µF for 5 V and 10 µF for 3.3 V. Do not substitute arbitrary tiny low-ESR MLCCs. Check temperature, DC bias, tolerance and parallel bypass effects.

### Analog connector protection

- Pressure divider, NTC excitation and RC filtering must withstand shorts to battery and ground and connector ESD.
- A nominal 3.3 V TVS often clamps too high to protect an ADC pin directly.
- LDOs generally cannot sink injected current. Clamping straight into 3.3 V can raise the rail or back-power the MCU.
- BAT54S plus a TL431 sink node alone does **not** solve powered-off ADC faults. Add an appropriate disconnect/fault-protected interface or otherwise verify powered-off behavior.
- Check worst-case Schottky leakage, forward drop, shunt accuracy/current, ADC injection limits and sample acquisition settling.
- Sensor ground shorted to battery is not solved by protecting the sensor’s supply pin.
- Sensor-supply variation and independent MCU ADC reference need calibration or ratiometric compensation.
- Previously considered alternatives were not selected: TPS7B4253-Q1 tracker was more expensive; TMUX7462F is non-AEC and needs at least 8 V supply; TMUX1308-Q1 injection-current marketing must not be mistaken for selected-channel battery-fault protection.

### Isolated oil-switch output

- User explicitly stated optocoupler replaces original oil-pressure switch and connects vehicle input to car ground.
- Exact engine code, original switch, number of switches, open-circuit voltage, sink current, low-state threshold and receiving module are unknown.
- A4 may involve cluster input; S4 may have multiple switches/thresholds. These were not authoritatively resolved. Do not infer behavior merely from “Bosch ECU.”
- TVS does not limit sustained current when optotransistor is ON and signal is shorted to battery.
- A series resistor can limit current but may prevent a valid low. Example only: 1 kΩ limits roughly 14 mA at 14 V but drops 1 V at 1 mA normal load.
- Final resistor/current-limited sink depends on measurements. More active protection may require additional circuitry and a supply on the output side.
- Define startup, brownout, reset, watchdog, sensor-disconnect, implausible reading and stuck-output warning states. Do not assume open or closed is universally safe.
- Comparator threshold, additional hysteresis, polarity and MCU/comparator control priority are undecided.

## KiCad handoff and current deliverables

The first draft targeted KiCad 9.0 or newer and used footprints from KiCad 9.0.0. Native schematic checks and ERC were still pending. The following inventory describes the files at that stage.

```text
oil-pressure-gateway-draft01.zip
oil-pressure-gateway/
  oil-pressure-gateway.kicad_pro
  oil-pressure-gateway.kicad_sch
  01-power.kicad_sch
  02-mcu.kicad_sch
  03-sensors.kicad_sch
  04-switch.kicad_sch
  Gateway.kicad_sym
  Gateway.pretty/
  sym-lib-table
  fp-lib-table
  BOM-DRAFT.csv
  CONNECTIVITY.json
  DESIGN-NOTES.txt
  VALIDATION.txt
  FOOTPRINT-REVIEW.txt
  FOOTPRINT-LICENSE.md
  SOURCES.json
  REVIEW.html
  01-power.svg ... 04-switch.svg
```

Read DESIGN-NOTES.txt, VALIDATION.txt and FOOTPRINT-REVIEW.txt before continuing. The following is a summary of those draft documents, not an independent electrical validation.

### Draft implementation and validation status

- Root sheet plus four functional sheets; 45 unique references; 33 named nets.
- Embedded symbols and project-local symbol/footprint libraries.
- Power chain, tracker, MCU, display signals, SWD, analog proposals, comparator reservation and isolated output are represented.
- Reported checks: parsed schematic/library/footprint files; unique UUIDs; sheet links; reconstructed connectivity matches CONNECTIVITY.json; assigned footprint pad numbers match symbols; polarity and ground separation checked.
- Fourteen unused MCU pins have intentional NC markers.
- Seven required but unresolved signal nets remain intentionally open. Do not bridge them simply to silence ERC.
- Thirteen footprints remain unassigned: J1, D1, R1, C1, C2, C3, C4, C6, C8, J3, J2, R30, R31.
- Native KiCad opening/rendering/netlist export/ERC not performed. SVG previews are generated diagrams, not native KiCad exports.
- No PCB, Gerbers, placement file, firmware, assembly order, simulation, thermal tests, fault tests or vehicle tests.
- BOM-DRAFT.csv is a review BOM, not an assembly-ready JLC upload.
- Supplier stock was unverified.

### Draft-only pin assignments and proposals

These were introduced in the schematic draft, not previously agreed resistor values or approved harness mapping.

- J1: 1 fused battery; 2 board ground.
- J2: 1 sensor 5 V; 2 sensor ground; 3 pressure; 4 NTC; 5 vehicle switch; 6 vehicle return.
- Bosch PST-F1 pin mapping in draft audit: pressure 2, supply 3, ground 4, temperature 5. PCB connector numbers differ from Bosch connector numbers; verify cavity view.
- J3 OLED: 1 GND, 2 VCC, 3 SCK/D0, 4 MOSI/D1, 5 RES#, 6 D/C#, 7 CS#. Physical connector TBD.
- MCU: PA0 pressure ADC_IN0, PA1 temperature ADC_IN1, PA5 SPI1 SCK, PA7 MOSI, PA4 software CS, PB1 D/C, PC6 OLED reset, PB0 reserved comparator input, PA8 switch request. PA13/PA14 SWDIO/SWCLK; verify boot option bytes.
- Five SWD pads: 3.3 V sense, ground, SWDIO, SWCLK, NRST.
- Proposed analog dividers: 22 kΩ/33 kΩ, ratio 0.6, pressure 0.5–4.5 V maps to 0.3–2.7 V. Proposed 10 nF filter; nominal divider Thevenin resistance 13.2 kΩ and time constant 132 µs.
- Proposed TL431 sink: 2 kΩ/10 kΩ adjustment gives approximately 2.994 V; 1 kΩ feed from 5 V approximately 2 mA before divider/other loads. Minimum shunt current, stability and protection margins unverified.
- NTC pull-up proposal 4.64 kΩ. The 55 kΩ divider loads the NTC; firmware must model that loading.
- Preliminary capacitor positions include 22 µF/10 µF LDO outputs and 2.2 µF/50 V tracker proposal. Exact parts, ESR and effective capacitance unresolved.
- Open boundaries: PRESSURE_PRECLAMP to ADC_PRESSURE_SAFE; TEMP_PRECLAMP to ADC_TEMP_SAFE; TEMP_EXCITATION_TBD has no supply; MCU_SWITCH_REQUEST to SWITCH_DRIVE_TBD; comparator inputs COMP_PRESSURE_TBD and COMP_THRESHOLD_TBD lack sources.

### Draft pinout cautions

- NCV4274C DPAK: 1 IN, 2/4 GND, 3 OUT; tab electrically ground. No enable pin. Reconcile symbol and footprint tab numbering.
- TLE4250-2G: 1 ADJ/EN, 2 GND, 3 IN, 4 OUT, 5 GND.
- STM32G031G8U3 UFQFPN28: draft audit says no additional exposed pad. Verify exact package drawing; do not substitute an exposed-pad QFN footprint blindly.
- TLV7031 DCK: 1 OUT, 2 VEE, 3 IN+, 4 IN−, 5 VCC.
- VOMA617A: 1 LED anode, 2 LED cathode, 3 emitter, 4 collector.
- TL431-Q1 DBZ: 1 cathode, 2 REF, 3 anode. TL432 uses different pin numbering.
- BAT54S-Q: 1 A1, 2 K2, 3 K1/A2. Draft uses ground at 1, signal at 3, positive sink at 2.

## Source references

Use exact manufacturer datasheets, not reseller AI descriptions, for electrical design and qualification.

- [NCV4274C datasheet](https://www.onsemi.com/pdf/datasheet/ncv4274c-d.pdf)
- [VOMA617A datasheet](https://www.vishay.com/docs/84433/voma617a.pdf)
- [Bosch PST-F1 datasheet](https://www.bosch-motorsport.com/content/downloads/Raceparts/Resources/pdf/Data%20sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf)
- [Exact Raystar display datasheet, manufacturer PDF on mirror](https://static.chipdip.ru/lib/101/DOC045101807.pdf)
- [Infineon TLE4250-2G product/lifecycle](https://www.infineon.com/part/TLE4250-2G)
- [TLE4250-2G datasheet](https://www.infineon.com/assets/row/public/documents/10/49/infineon-tle4250-2g-datasheet-en.pdf)
- [STPS1H100-Y datasheet](https://www.st.com/resource/en/datasheet/stps1h100-y.pdf)
- [Liown SM8S datasheet](https://www.liownsemi.com/upload/file/contents/2025/05/68244d88655e6.pdf)
- [BAT54S-Q datasheet](https://assets.nexperia.com/documents/data-sheet/BAT54S-Q.pdf)
- [TL431-Q1](https://www.ti.com/product/TL431-Q1)
- [Bourns SMBJ-Q datasheet](https://www.bourns.com/docs/product-datasheets/smbj-q.pdf)
- [TI automotive input reference TIDA-01167](https://www.ti.com/tool/TIDA-01167)
- [TI automotive transient discussion](https://www.ti.com/lit/an/slyt818/slyt818.pdf)
- [Analog Devices ADC protection discussion](https://www.analog.com/en/resources/technical-articles/protecting-adc-inputs.html)

Verified JLC product pages for proposed protection:

- https://jlcpcb.com/partdetail/Liown-SM8S24CA/C2990549
- https://jlcpcb.com/partdetail/ST-STPS1H100AY/C181833
- https://jlcpcb.com/partdetail/InfineonTechnologies-TLE42502G/C976300
- https://jlcpcb.com/partdetail/Nexperia-BAT54SQR/C7507573
- https://jlcpcb.com/partdetail/TexasInstruments-TL431AQDBZRQ1/C97741
- https://jlcpcb.com/partdetail/BOURNS-SMBJ24AQ/C3715014

## Recommended continuation

1. Open the existing KiCad 9+ project and run native ERC; preserve intentional unresolved boundaries until designed.
2. Resolve vehicle switch electrical requirements and warning truth table.
3. Design powered-off sensor input fault protection and protected NTC excitation.
4. Verify surge/LDO coordination, fuse/filter sizing and regulator thermal/stability margins.
5. Resolve display temperature limitation and remaining mechanical/footprint selections.
6. Select exact passives and display connector, recheck live JLC orderability and lifecycle, then finalize the schematic.
7. Proceed to PCB layout and meaningful hardware validation only after these design decisions are resolved.

Do not claim stock is reserved, the schematic passes native ERC, or the circuit meets automotive immunity standards without new evidence.
