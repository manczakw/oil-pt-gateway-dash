# SCHEM-18 · Bench Rev J harness

[Sensor schematic, page 3](../02-bosch-and-harness.kicad_sch) · [Display, page 6](../05-spi-oled.kicad_sch) · [Bench checks](bench-checks.md)

The Bosch PST-F 1 replaces F1. The isolated emulator plugs into the original switch circuit. Both variants use separate J1 and J2 connectors. The two pressure channels share one external signal. Use an isolated receiver simulator until the Audi BGB circuit and failure behavior have been verified.

## Two FULL boards and one shared display

The [DigiKey harness supplement](../order/Harness-DigiKey-import.csv) covers these ten lines. They are already included in the [complete import](../order/FULL-x2-with-harness-DigiKey-import.csv). The owner will crimp the contacts and has the sealed Bosch plug. All prices below are net line totals from the 28 December 2026 basket.

| Use | Part | Qty | Net zł |
|---|---|---:|---:|
| J1 power header | Molex 43045-0209 | 2 | 23.78 |
| J2 sensor and isolated switch header | Molex 43045-0609 | 2 | 29.62 |
| J3 display header | Molex 505567-0771 | 2 | 11.06 |
| J1 two-way housing | Molex 43025-0200 | 2 | 2.88 |
| J2 six-way housing | Molex 43025-0600 | 2 | 4.08 |
| J1 and J2 sockets, 16 used and 84 spare at the pack minimum | [Molex 43030-0038](https://www.molex.com/en-us/products/part-detail/430300038) | 100 | 32.79 |
| J3 seven-way housing | Molex 505565-0701 | 2 | 2.96 |
| J3 sockets, 14 for two plugs and 6 spare | [Molex 505431-1000](https://www.molex.com/en-us/products/part-detail/5054311000) | 20 | 3.12 |
| Display end, 2.54 mm seven-way housing | [Harwin M20-1060700](https://www.harwin.com/products/M20-1060700) | 1 | 1.28 |
| Display end, 7 sockets and 3 spare | [Harwin M20-1160046](https://www.harwin.com/products/M20-1160046) | 10 | 2.88 |

Build one short OLED cable to swap between boards with power off. Keep the second J3 housing and its contacts in reserve. Use 26–30 AWG stranded wire with **0.78–1.02 mm** insulation diameter at J3. The 0.75 mm² FLRY-B is too large for J3. Wire, tools and strain relief are separate. The [white display drawing](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=8) shows the seven-pin header fitted. Check the actual posts against Harwin’s 0.64 mm square specification. Mark pin 1 on the unkeyed plug and secure it against reversal and movement.

Place the harness fuse near the source. D1 shunts surges at J1 ahead of D2. F2 sits in the FULL buck branch only. It cannot protect the supply lead or U1. Verify [fault current, input peaks and recovery](bench-checks.md#input-protection) before considering a vehicle feed.

## Wiring

The table shows the **PCB from above**, with the plugs entering from the left and J1 above J2. The connector housing's mating face and wire-entry face are mirror views. Identify cavity 1 from the molded mark. Verify every connection with both ends unplugged and the supply off.

| Header and row | Pad nearer the left edge | Pad nearer the board center |
|---|---|---|
| J1 power | **1** fused ignition supply | **2** board GND |
| J2 upper | **3** sensor +5 V → Bosch 3 | **6** sensor GND → Bosch 4 |
| J2 middle | **2** pressure → Bosch 2 | **5** temperature → Bosch 5 |
| J2 lower | **1** isolated switch return | **4** isolated switch signal |

Locating the isolated pair at the lower end puts both pins near D5 and U6. Keep J2/1 and J2/4 isolated from board ground, including J2/6. Verify [Bosch connector numbering](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) against the actual sensor. Use a dummy load for the vehicle switch. The Audi BGB receiver, bias, polarity, contact current and diagnostics remain unverified.

J3 retains the small seven-way locking SMT header. In J3 pin order 1–7 the signals are GND, display 3.3 V, CS, SCK, MOSI, D/C and reset. The corresponding [white Raystar OLED pins](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=7) are **1, 2, 7, 3, 4, 6, 5**. Check the crossover and [verify the 3.3 V rail](bench-checks.md#full-supply-and-adc-checks) before connecting the module with power off.

## Mechanical and assembly checks

- **J3 on rev.1.0.1** has its mating face 0.50 mm inside the right edge and the outer hold-down lands 0.98 mm inside. The [Molex 505567 drawing, sheets 2–3](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/505/505567/5055670471_sd.pdf#page=2) specifies the pad pattern and trace restrictions. It shows a 1.6 mm reference board and gives no minimum edge setback. The setback is a layout choice. Check insertion, latch release and strain relief with the 505565-0701 housing on the actual 0.8 mm PCB.
- The [Molex 43045 drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450209_sd.pdf) and [component-side figure](https://www.tvsat.com.pl/pdf/4/430451009_sd_molex.pdf) define the two-row right-angle headers with SMT solder nails. Their local footprints use 1.27 × 2.92 mm contacts and 3.43 × 1.65 mm nails. The spans across nail lands are 11.20 mm and 17.20 mm. The footprints reserve front copper keepouts at the tabs.
- With both headers at −90°, nail midpoints are (50.50, 61.00) and (50.50, 76.25) mm. The nearest nail copper is 0.775 mm inside the left edge. The closest J1 nail corner clears the nominal Ø6 mm H1 washer by about 0.79 mm. Allow approximately 3 mm of housing overhang, plus room for both plugs, latch access and wire bends.
- Check fit on a 1:1 print and test retention on the 0.8 mm board. The connector drawing recommends about 1.6 mm. Support the PCB and strain-relieve the harness independently. Contacts in the first row sit partly under the housing. Apply paste before seating. Check paste volume, coplanarity and nail wetting when applying paste by hand.
- Confirm the 0.75 mm² wire insulation measures **at most 1.85 mm** for [43030-0038](https://www.molex.com/en-us/products/part-detail/430300038). Check the [crimp tooling specification](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationtoolingspecificationpdf/638/63828/ATS-638280200-001.pdf), inspect and pull-test samples. If the jacket exceeds the limit, use a properly rated splice and compatible pigtail. J3 needs smaller wire and separate contacts.

## Alternative direct-wire build

Leave J1–J3 empty and solder short, flexible leads to the numbered signal lands. Insulate, label and anchor every lead to a separate support before moving the board. Never use the SMT retention nails as signal contacts. Fit a separate splice to thicker harness cable away from these pads. Check pin-to-pin continuity and isolation with the supply disconnected. Use an external fuse, a current-limited 12 V source and a floating receiver simulator. J2.1 must never return through a grounded probe or board GND.
