> **Historical reference.** See the [design history](../../README.md) for the original sources. Use the [current PCB guide](../../../pcb/README.md) for new builds.

# SCHEM-17 thermal review

**26 December 2026 · Placement A · LCSC component revision · Bench prototype · Thermal sign-off open**

See the [vehicle temperature audit](../safety/vehicle.md#temperature-verdict) and [footprint land temperatures](../safety/lands.csv) for additional limits on the indicators, connectors, display, sensor and eFuses. The junction estimates below do not qualify either build for an in-car installation.

[Heat maps](heat.png) · [25 operating cases](results.csv) · [Copper and model comparisons](comparisons.csv) · [Reproduce the simulation](#reproduction) · PCB[^source-1]

**The extended-temperature reference solves the previous rating problem at the intended loads. The Full build still needs a cooling test.** The [new reference](https://www.ti.com/product/LM4050-N-Q1/part-details/LM4050QAEM3-2.5/NOPB) covers 125 °C ambient and junction. With weak cooling and high losses the Full buck and 5 V regulator exceed the 125 °C project target. In that case the analog-only 5 V regulator reaches 110.5 °C. These are steady-state predictions, with no measured worst case yet.

## Estimated junction temperatures

Assume 80 °C local ambient and 30.7 mA at U1 including 12.5 mA to the remote sensor. Full adds 12 mA of logic and a 50 mA external display at U2. Voltages are measured in the model after D2. Temperatures are in °C before reserve. Aim for **120 °C or less** to keep 5 °C in hand against 125 °C.

| Build and case | Input | U1 analog LDO | U2 digital LDO | U16 buck | U13 reference | Board heat |
|---|---:|---:|---:|---:|---:|---:|
| Full, charging | 14.4 V | 104.9 | 93.2 | 102.7 | 94.0 | 0.753 W |
| Full, reference cooling | 16 V | 108.3 | 94.0 | 105.7 | 95.5 | 0.825 W |
| Full, weak cooling alone | 16 V | **120.8** | 105.6 | 118.0 | 107.6 | 0.825 W |
| Full, adverse | 16 V | **126.5** | 110.9 | **134.5** | 113.6 | 0.989 W |
| AnalogOnly, charging | 14.4 V | 99.9 | absent | absent | 88.6 | 0.429 W |
| AnalogOnly, reference cooling | 16 V | 102.9 | absent | absent | 89.6 | 0.482 W |
| AnalogOnly, adverse | 16 V | 110.5 | absent | absent | 96.7 | 0.482 W |

Reference cooling uses 10 W/(m² K) combined convection and radiation per face, 70% buck efficiency and 2 mA U2 ground current. Charging assumes 73% efficiency. Weak cooling halves the heat transfer coefficient. Adverse combines weak cooling with 55% efficiency and 5 mA U2 ground current. These assumptions bracket unknown enclosure and load behavior.

![Simulated temperatures with both populations at reference and adverse conditions](heat.png)

Full front and rear surface maxima are 104.7 and 100.5 °C in the reference case, 132.3 and 118.8 °C in the adverse case. At fixed losses and cooling, every estimate shifts with local ambient. A 120 °C buck target under the adverse assumptions needs about **65.5 °C local ambient or less**, before any additional model uncertainty.

## What changes the result

- **Sensor overload.** The former 51 mA nominal setting allowed the 50 mA study at `7cb152f` to reach 130.4 °C on Full and 125.2 °C on AnalogOnly at U1. With [R85 at 261 kΩ](../watchdog-margins.md#sensor-overload-setting), simulating 25.425 mA through U3 gives **115.0 and 109.7 °C** at U1. A separate 34 mA sensitivity gives **120.6 and 115.3 °C**. All use 16 V and reference cooling. The new cases allow 2.5 mA for loads at the sensor rail, with 22.925 or 31.5 mA at the remote load. The lower limit helps under overload. It does not lower ordinary sensor demand. These simulations keep the output up, so they cannot predict short-circuit dissipation, retry or inrush.
- **Buck efficiency.** The [1 MHz buck](../split-supply.md#digital-protection-and-switching) costs less and supports pulse skipping. At 16 V with reference cooling, 85–55% efficiency gives 97.6–118.2 °C. [TI Fig. 21](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=27) suggests roughly 78% at 12 V and 59% at 24 V around 64 mA with its own 5 V circuit. The board inductor, capacitor bank, input voltage and temperature differ. No measured improvement over forced PWM is assumed. Verify losses and [watchdog noise immunity](../watchdog-and-wiring.md#bench-priorities).
- **Package paths.** Sending all converter loss through the buck switch land alone gives 123.1 °C under reference cooling and 169.4 °C adverse. This tests an extreme, uncertain heat path. The usual model with higher U2 ground current of 15 mA gives adverse U1/U2/U16 of 129.3/115.6/140.8 °C. The 15 mA data point applies at a much larger 250 mA load.
- **Copper.** The [53 stitches and larger pours](../routing-plan.md#ground-pours-and-stitching) reduce reference Full U1/U2/U16 from 110.0/95.1/107.4 to 108.3/94.0/105.7 °C. AnalogOnly U1 falls from 104.3 to 102.9 °C. The [TI stack recommendation](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=37) modeled with 70/35/35/70 µm copper and unchanged dielectrics gives 120.3/110.0/127.5 °C adverse on Full. Even this hypothetical 0.91 mm stack leaves the buck above target. Retain the lower-cost 0.8 mm board for bench tests.
- **Higher input and forced loads.** At 18.5 V with normal loads and adverse assumptions, Full reaches 132.4/112.7/137.4 °C and AnalogOnly U1 reaches 116.5 °C. U17 may already disconnect. Forcing 34 mA through U3 and 107 mA through U2 plus 15 mA U2 ground current gives 164.2/135.2/177.6 °C at 18.5 V. AnalogOnly U1 reaches 135.9 °C. Values beyond operating limits flag untenable conditions. The solver continues without shutdown, foldback, supply collapse or damage.

## Decision and bench work

1. Use [one of each population](../lcsc-jlcpcb-2026-12-26.md) to compare the same copper with and without the digital branch. Confirm U13 current, drift, NTC calibration, the [U14 restart budget](../watchdog-margins.md) and U5 thresholds before heat testing.
2. Start with a current-limited fixture, independent pressure warning and isolated dummy receiver. Measure current before and after the sensor branch, U2 ground current, OLED current at maximum intended brightness, actual protected input voltage and U16 input/output power. Measure input minus output power across the buck **including L1**. Test both populations at room temperature before controlled hot soak. Check thermal and electrical stop limits before increasing load or ambient.
3. Log local air and enclosure temperature, U1 and U2 tab copper, U16 case and nearby ground, U13 and the back of the PCB until stable. Use insulated probes on accessible copper. Keep conductive probes off the switch node. Check readings with the actual fasteners, case, wiring and mounting orientation. Use the appropriate package metrics to infer junctions from measurements. Refit the cooling and loss inputs. If the Full assembly misses the margin, prioritize lowering enclosure temperature and converter losses.
4. Keep the vehicle warning independent. Recheck the [loaded startup margin and powered open-wire fault](../watchdog-margins.md). Converter ripple, EMI, parasitics, load dump, TVS pulse energy, component derating, startup and fault timing are outside this steady-state simulation. Fabrication release and vehicle validation remain open.

## Method and evidence

[Extraction](extract.py) uses the saved fills and project [copper union](../verify-corners.py) in KiCad 10.0.8. The 70 × 52 mm rectangle contains 329 plated through vias and nine plated through-hole pads. The same assembly matrix[^source-2] selects 176 fitted parts or 96. Unused copper remains in AnalogOnly. The solver rejects a heat source on an unfitted part.

| From top to bottom | F.Cu | In1.Cu | In2.Cu | B.Cu |
|---|---:|---:|---:|---:|
| Copper thickness in µm | 35 | 15.2 | 15.2 | 35 |
| Polygon area after drills in mm² | 1,762.34 | 3,195.99 | 2,062.26 | 2,878.33 |
| Modeled area in mm² | 1,762.66 | 3,196.17 | 2,062.26 | 2,878.82 |

[The thermal model](model.py) solves steady heat conduction on four coupled grids. At 0.10 mm pitch, 1,443,032 board nodes remain after drill removal. Subcells sample the conducting length across each edge at 12.5 µm. Each plane owns half of each adjacent dielectric. Through-plane conductance includes laminate and the plated barrels distributed around each drill. The three dielectric thicknesses are 210.4/248.4/210.4 µm. Both mask layers are 15.2 µm. Engineering assumptions are 380 W/(m K) copper, 0.30 laminate, 0.20 mask and 20 µm barrel plating. A 15 µm barrel and 0.22 laminate sensitivity raised adverse U16 by 1.52 °C.

Both faces exchange heat with the same surroundings. Edges are insulated. No credit for the enclosure, fasteners, leads or direct package cooling. A uniform effective coefficient on each projected face approximates obstruction and radiation. There is no airflow or enclosure simulation. Losses are fixed in each run, with hot corners and efficiency sweeps in place of measured temperature-dependent curves.

### Inputs and heat paths

| Connection | Calculation or assumption | Source and limitations |
|---|---|---|
| U1 analog supply | (protected input − 4.95 V) × analog current + input × 2 mA. 0.371 W at 16 V, 30.7 mA. Through GND tab 4. | [TI TPS7B83-Q1 §§6.4–6.5](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4), 11.5 K/W to bottom. Loaded ground current is a project allowance. |
| U2 digital LDO | (5.18 − 3.23 V) × digital current + 5.18 V × ground current. 0.131 W in the reference case. Through GND tab 2. | [onsemi NCV4274C pp. 3–4](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf#page=3), 5.8 K/W junction to case. Both LDOs add 0.10 mm assumed solder at 50 W/(m K) using the tab area. |
| U16 and L1 | 5.18 V feeds U2 input and the feedback divider. Loss = output power × (1/efficiency − 1). Allocate 95% to U16 and 5% to L1. Reference U16/L1 losses are 135/7 mW, adverse 270/14 mW. | [TI LMR36006 pp. 5–7 and 27](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=5), 23.3 K/W effective junction to board. The plotted test conditions do not establish efficiency at 1 MHz automatic mode, 5.18 V and this load. |
| U13 reference | Approximate 4.5 mW through its three lands. | [TI LM4050-N §5.4](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf#page=5), 57.7 K/W junction to board. Local board heating dominates. |
| Other losses | 0.60 V at D2, 0.8 Ω eFuse paths, 1 Ω R89, 0.1 Ω U10. Spread 18.2 mA analog overhead (including 0.7 mA extra allowance for the bias change) among the optocoupler drive, comparators, reference and bias networks. Allocate 95% of logic heat to U4 and 5% to U8. | [Power allocation](simulate.py) balances input against the remote loads and board losses. Small divider and indicator loads are grouped. Individual passive heat and trace losses lack measured data. |

Each junction connects to its actual lands through parallel thermal paths. U16 uses 60% of the package conductance to switch pad 12 and 10% each to pins 1, 2, 10 and 11. Pin 3 is externally strapped to SW with no modeled internal die path. Heat flow varies with local temperature. This split is assumed. The package values approximate the real die and lead frame. No junction-to-ambient figure is added to the simulated PCB rise. See [TI thermal metrics](https://www.ti.com/lit/an/spra953d/spra953d.pdf#page=10). DNP components contribute no package path. All other heating enters the appropriate front pads.

### Numerical checks

[Solver checks](check.py) compare a uniformly heated slab with its analytic solution, check matrix symmetry and zero net internal heat at uniform temperature and compare raster area against polygon area. The conjugate-gradient solve uses algebraic multigrid. Across the archived cases, heat imbalance was below 5 nW and relative residual below 2 × 10⁻⁸. The largest junction change between the 0.10 and 0.05 mm grids for the two main cases on both builds was 0.12 °C. The 0.20 mm comparison changed estimates by up to 0.47 °C. These check the numerical solution only. Package heat distribution and the cooling boundary dominate real uncertainty.

## Reproduction

Run inside the placement directory. Save filled zones and run the [native checks](../routing-plan.md#checks-on-the-saved-board) first. Use a Python interpreter with KiCad 10 `pcbnew` for extraction. The separate solver used Python 3.13.5, NumPy 2.2.4, SciPy 1.15.3, PyAMG 5.3.0 and Pillow 11.1.0 with DejaVu Sans. Set `PCB_PYTHON` to the executable for the first command if different.

```bash
work=$(mktemp -d)
"${PCB_PYTHON:-python3}" thermal/extract.py oil-pressure-gateway-placement.kicad_pcb "$work/board.json"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 thermal/check.py "$work/board.json"
python3 thermal/simulate.py "$work/board.json" "$work/current"
python3 thermal/plot.py "$work/board.json" "$work/current" "$work/heat.png"
python3 thermal/explore.py "$work/board.json" "$work/current" "$work/thermal.html"
```

Open `thermal.html` in the output directory to switch between ten paired cases and vary ambient. CSV columns give watts, conductance-weighted land temperatures and junctions. The solver also saves per-case power allocations and front temperature arrays. Recreate [comparisons.csv](comparisons.csv) with the following independent runs, each in a different output directory.

| Run | Change from default | Cases |
|---|---|---|
| previous | Extract only the PCB from `56d6d84`, use the current heat inputs | `--cases hot weak adverse` |
| coarse / fine | `--pitch .2` or `--pitch .05` | `--cases hot adverse` |
| laminate | `--plating 15 --fr4 .22` | `--cases hot adverse` |
| thick | `--heavy-copper` | `--cases hot adverse` |

PCB SHA-256 is `4ef5e7afe740630762eac05f9ccf29534a86690b8b15255460e6f7f924f7253f`. The updated U16 mask openings leave the extracted copper, pad contacts, drills and thermal stack unchanged. The solver approximates the mask as a uniform coating.

[^source-1]: [Recovery bundle](../../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_pcb`
[^source-2]: [Recovery bundle](../../README.md#recover-earlier-files) · `0276140:archive/schem-17/assembly-variants.csv`
