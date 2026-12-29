# OIL LINK · Snap-fit cases

**29 December 2026 · Gateway rev.1.0.1 · White Raystar 1.54-inch OLED · First fit print**

[Print the compact OLED pair](parts/oled-compact.3mf), [print all four parts](parts/OIL-LINK-1.0.1.3mf) or use the individual STLs below. Each enclosure takes two printed pieces. The locating pins, stops and release tabs are integral. No screws, inserts, adhesive or separate light pipes are required.

[![Both cases and the Bosch PST-F 1 at the same scale](renders/beauty.jpg)](renders/system.gif)

[Animated system view](renders/system.gif) · [Print files](parts/) · [All renders](renders/)

| Assembly | Parts in print orientation | Closed size in mm | Release tabs |
|---|---|---|---|
| Gateway | [Tray](parts/gateway-tray.stl) and [cover](parts/gateway-cover.stl) | 78.8 × 60.8 × 19.4 | Two on each long side |
| Compact OLED | [Back](parts/oled-back.stl) and [bezel](parts/oled-bezel.stl) | 46.0 × 41.6 × 9.0 | One on each short side |

Use the gateway cover with **rev.1.0.1**. The earlier rev.1.0.0 places the LEDs elsewhere. Both FULL and FALLBACK fit the same tray. On FALLBACK the 3V3 and DBG windows and the J3 opening are unused. Dimensions exclude plugs and cable bends.

The gateway cover is flat above the five windows. Removing the recessed label strip leaves the light channels, OIL LINK engraving and snap fit unchanged. With the vents at the top, the windows line up with **OPEN, 12V, 5V, 3V3 and DBG** from left to right. The PCB retains its silkscreen labels. If you already printed the tray, only the [cover](parts/gateway-cover.stl) needs reprinting.

## Bosch PST-F 1

![Two views of one sensor showing the threaded end and keyed socket](renders/bosch-pst-f-1.jpg)

[Download the sensor STEP](reference/bosch-pst-f-1.step) · [Parametric source](sensor.py) · [Bosch drawing, page 2](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=2)

The system uses one Bosch **026154401F**. The two views show opposite ends of that sensor. It is a purchased part. The assembly renders show relative size and omit the harness. They do not show installed locations.

The external model follows the 27 January 2026 Bosch Motorsport drawing. Z = 0 is the underside of the hex. The probe points toward negative Z. Nominal dimensions are 52.4 mm overall, 27 mm across the flats, a 26 mm collar and an M10 × 1 thread. The shoulder sits 14 mm below the hex and the probe extends another 4.94 mm. The end view locates contacts 2–5. The connector wall, keys, contact depths, thread profile, runouts, port details and finishes are approximations based on the drawing and photograph. Use the manufacturer’s interface drawings and actual hardware for any clearance, mating or sealing decision.

## Compact OLED

**The whole OLED flashes twice per second during the low-pressure warning.** [Watch the last two seconds](renders/oled-low.gif) · [View a still](renders/oled-compact.jpg)

![Compact OLED showing oil pressure and temperature, then a flashing LOW warning](renders/oled-compact.gif)

[Native 128 × 64 animation](renders/oled-128x64.gif) · [Display generator and samples](oled_preview.py)

**Print both matching halves.** The compact back fits inside the new plain bezel. The previous 52.4 × 48 × 14.6 mm pair used upright clips. Moving the springs into the back plate reduces the footprint by 24% and the shell thickness by 38%. The 1.2 mm walls and 0.6 mm nominal space around the board add 1.8 mm per edge. The 38.6 × 21.3 mm clear window stays the same size.

**Leave room behind the display.** The rear pins extend about 3.3 mm beyond the shell when unplugged. Provide a recess for them and keep them off conductive surfaces. With the plug attached, allow 12 mm behind the case plus room for the wire bend. The preview omits the rear wiring.

### Screen preview

The five-second loop uses the [v0.8.1 dashboard simulator](../firmware/sim/core.c) and the [firmware display code](../firmware/src/screen.c). **LOW** stays steady at key-on. After warm-up, the display holds **3.4 bar and 98 °C** from 2.7 to 3.3 s, as shown in the stills. At **3.5 s**, pressure falls to 1.80 bar and triggers three [full-screen flashes](../firmware/WARNINGS.md#display-behavior) through idle and shutdown. Each cycle shows the inverted image for 240 ms and the normal image for 260 ms. The digits and bars keep updating.

The [generator](oled_preview.py) compresses cold start, warm-up, driving, idle and shutdown into 50 simulated sensor inputs. Each lasts 100 ms at a 5 V sensor supply, so the firmware filters and warning timer run at their normal 20 ms scan interval. Both assembled views use the same display pixels. The two-second clip uses the end of the full replay to preserve the warning state.

To export the native GIF, a 4× enlargement, the short LOW clip and a CSV of all inputs, run these commands from this directory in a Linux Python 3.10+ virtual environment with a C11 compiler available as `cc`. The generator builds the simulator in a temporary directory.

```sh
python3 -m pip install Pillow
python3 oled_preview.py production
```

## Print

1. Import the OLED 3MF as two objects, the combined 3MF as four objects, or choose one STL pair. Use **millimetres, 100% scale**. The display plate occupies 46.0 × 90.6 mm and the combined plate occupies 135.4 × 129.8 mm before skirts or brims. Keep the two covers face down and the two backs flat with locating pins pointing up, as supplied.
2. Start with opaque PETG for a bench sample. Use a clean, flat build surface suitable for the filament. Calibrate the first layer and check that all five circular openings stay clear.
3. The tested PrusaSlicer 2.9.4 setup used a 0.4 mm nozzle, 0.20 mm layers including the first, 0.42 mm first-layer width, Arachne perimeters, three walls, five top and bottom layers, 100% rectilinear infill, 90° bridge angle and zero elephant-foot compensation. No supports or brim. Solid fill eliminated a long internal bridge warning in the thin cover. The 3MF contains geometry only. Keep the machine and material profile for your own printer.
4. At 1.75 mm filament diameter the example slices use about **2.04 m for the OLED pair** or 14.09 m for both cases. Deburr the locating pins, side windows and guide edges. Check that each tab moves independently. Test the empty shells and reopen them before inserting electronics.

## Fit and release

![Interior view of the four prints. The covers are on the left and their matching backs on the right.](renders/parts.jpg)

**Gateway.** Disconnect power and unplug the harness. Orient the tray with the pair of tabs nearer the right edge on the J3 side. The centre of the right-hand tab on each long wall is 20.3 mm from the right edge. Seat H1–H4 on the four pins with components up and the two large plugs on the left. Program through J4 with the lid off. Align the five channels with the LED row and lower the cover straight down. Press the rim near each tab until the seam closes. Stop if the board bends or the cover rocks.

**Display.** Hold the back with its U-shaped opening at the top. Let the pins hang free through the opening. Place the screen face up with the header along that edge. Seat all four corners on the pads using the two diagonal locating pins. Check the folded ribbon at the bottom and remove the protective film according to the module instructions. Orient the plain bezel with the narrower border above the picture. The two side windows should line up with the hooks, just above the midpoint. Lower the bezel squarely and press only on the rim. Four edge tabs on the back set the depth. Check that the plate sits flush and the glass carries no load. The small recessed triangle on the rear identifies pin 1 on the right with the opening at the top. Confirm plug orientation before connecting.

**Opening either case.** With power off, unplug by the housings. Press the exposed hooks inward through the side windows with a blunt plastic tool, just enough to clear the wall. Lift the seam slightly on that side and release the other side. Avoid levering against a board or the glass. If the latch is tight, remove flash and check dimensions before applying more force.

![Straight-on view of the five LED windows, the offset OLED aperture and the Bosch sensor](renders/top.jpg)

The overhead view lights all five lamps to show window alignment. The displayed pressure and temperature are independent of this lamp test.

## Fit checks before relying on a print

- **Board supports.** The 70 × 52 × 0.8 mm board sits 2 mm above the inside floor. Ø2.2 pins enter Ø2.7 plated holes on 61.8 × 45 centres. Check the finished holes, solder protrusions and the J1 retention pad near H1. The nominal vertical gap at the upper stops is 0.25 mm for the gateway and 0.45 mm for the display.
- **Latches.** The gateway guides and the OLED back plate have 0.25 mm nominal clearance per side. The two OLED arms flex into 1.3 mm relief slots along the back. The gateway hooks engage 0.55 mm and the display hooks 0.45 mm. Both have 0.20 mm axial play at the window. Check seating and release on a sample before repeated use. Layer bonding, warping, material creep and actual hook force remain untested.
- **Plugs.** The J1, J2 and J3 openings are 10.4, 16.4 and 16.8 mm wide. The gateway roof gives 12.2 mm above the nominal PCB. J3 sits 0.50 mm inside the edge. A curved finger recess exposes its latch. Check the actual mating and removal motion of both large plugs together and the crimped J3 lead. Anchor the harness separately.
- **Indicators.** The five isolated, tapered channels start at Ø3 on 7 mm centres. Their rims sit 1.6 mm above the PCB to clear nearby resistors. Check each lamp individually for daylight visibility, viewing angle and light leakage. OPEN reports the command with 5 V present. It cannot confirm contact position.
- **Display.** The aperture sits 1.855 mm above PCB centre. The 43.6 × 39.2 mm pocket leaves 0.35 mm per side for the largest centred board (42.9 × 38.5). Centre it by hand. The 4.2 mm seat height leaves 0.50 mm behind components at the 2.5 mm height limit. The front stops sit at 5.65 mm, giving 7.8 − 5.65 − 1.76 = 0.39 mm clearance to the tallest glass when the board touches the stops. These are geometric margins before print error. Confirm the socket fits through the 21.6 mm rear opening and check the corners of a lit test pattern.
- **Environment.** These vented prototypes have no sealing, vehicle or temperature qualification. Check temperatures with the cover installed, especially around the input and buck. No physical print or assembled hardware test has been performed.

## Evidence and regeneration

Gateway geometry follows the [rev.1.0.1 board and connector notes](https://github.com/manczakw/oil-pt-gateway-dash/blob/2737960d6b2fce5cfddc7f20e440284c5dc02abb/oil-pressure-gateway-placement/enclosure-review.md) and [harness](https://github.com/manczakw/oil-pt-gateway-dash/blob/2737960d6b2fce5cfddc7f20e440284c5dc02abb/oil-pressure-gateway-placement/wiring.md). The OLED follows the [Raystar REA012864AEWAP3N0000 drawing, page 8](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=8) and [Harwin M20-1060700 housing](https://www.harwin.com/products/M20-1060700). These are nominal interfaces. Fit allowances are design choices for a first print.

Run in this directory with Python 3.13, a virtual environment and DejaVu Sans Bold installed for the engraved OIL LINK name.

```sh
python3 -m pip install -r requirements.txt
python3 cases.py
python3 verify.py
python3 sensor.py
```

[Source](cases.py) builds around each board centre with +Y up in the front view and +Z toward the viewer. STEP assemblies retain this orientation. With the [OIL LINK board](../pcb/OIL-LINK.kicad_pcb) present, the script writes `gateway.step` and `oled.step` to the local `enclosure/production/` directory. The standalone bundle uses `step/`. Only the printable exports in `parts/` turn the front halves over.

[Sensor generation](sensor.py) writes a separate visual reference under `reference/`. It reopens the STEP to check the seven solids, overall dimensions, thread diameter, collar and contact centres. Pass `--meshes production/sensor` to export the four render meshes grouped by finish. The sensor is excluded from both print plates.

[Verification](verify.py) checks the board anchors and LED positions against the saved KiCad file when available, reimports the STEP and print files, and checks closed solids, size, latch engagement and a vertical insertion sweep at 0.5 mm increments with the flexible hook tips excluded. It checks simplified board, plug, display and sightline envelopes. It does not simulate elastic deformation, cable stiffness, optical performance or tolerance extremes. The checks also cover the flat surface above the LED windows, plain lower bezel, maximum centred board insertion and spring relief slots. Both final plates sliced without warnings in the tested setup.
