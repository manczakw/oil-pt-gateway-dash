# Four-layer thermal geometry and solver checks

Run from the [KiCad project](../../) after saving filled zones and running the [board checks](../README.md). The extractor uses KiCad 10.0.8 Python with `pcbnew` and the [shared copper geometry](../copper_checks.py). Set `PCB_PYTHON` to that interpreter if different. The separate mesh check was tested with Python 3.13.5, NumPy 2.2.4, SciPy 1.15.3 and PyAMG 5.3.0.

```sh
work=$(mktemp -d)
"${PCB_PYTHON:-python3}" tools/thermal/extract.py OIL-LINK.kicad_pcb "$work/board.json"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 tools/thermal/check.py "$work/board.json"
```

[Extraction](extract.py) records copper, stack, plated holes, front lands and the PCB hash. [Checks](check.py) compare the [steady-state solver](model.py) with an analytical slab, then test matrix symmetry, heat conservation and copper area within 0.1% per layer at 0.10 mm pitch. Keep assertions enabled.

**These checks do not predict component temperatures.** For a new run, derive losses and package-to-land paths from the current parts and fitted BOM for each build. Set cooling, plating and laminate properties from the actual assembly. Compare predictions with enclosure measurements before using them for thermal limits.
