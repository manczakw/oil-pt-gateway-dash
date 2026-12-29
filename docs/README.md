# Engineering history

Start with the [current design](../pcb/README.md) and [status](../STATUS.md) for the latest SCHEM-18 revision. The files below explain earlier decisions. Pin numbers, device limits, prices, failure modes and simulation inputs belong to the revision each report names.

| Topic | Earlier evidence |
|---|---|
| Original requirements and decisions | [Handoff](reviews/OIL-PRESSURE-GATEWAY-HANDOFF.md), [engineering notes](project-notes.md) and [former file map](repository-map.md) |
| Sensor and isolated output | [SCHEM-16 watchdog fixes](reviews/SCHEM-16-watchdog-fix-results.md), [SCHEM-17 safety review](schem-17/safety/README.md), [vehicle tests](schem-17/safety/vehicle.md) and [harness](reviews/SCHEM-17-harness.md) |
| Power and layout | [SCHEM-17 design](schem-17/README.md), [routing](schem-17/routing-plan.md) and [thermal assumptions and results](schem-17/thermal/README.md) |
| SCHEM-18 bench builds | [Rev D pre-order review and checksums](reviews/pre-order-review.md) and [Rev G build notes and estimates](reviews/rev-g.md) |
| Sourcing | [Part provenance](parts/README.md), [supplier comparisons](reviews/sourcing/), [Bench A costs](bench-a/cost-options-2026-12-26.md) and [Poland quote](bench-a/quote-2026-12-26.md) |

Use the [current verification scripts](../pcb/tools/README.md) and [thermal geometry checks](../pcb/tools/thermal/README.md) for the live board. The Python scripts here preserve the old calculations for review. Several require retired CAD, data or libraries. To reproduce them, use the matching Git snapshot in a separate directory.

## Recover earlier files

The history on `main` starts with OIL LINK rev.1.0.1 (Bench Rev J). Two local backups preserve earlier commit IDs and source paths for reproducing historical tests. A clone from GitHub omits both bundles.

| Local bundle | History |
|---|---|
| `oil-pt-gateway-dash-06a3884.bundle` | 84 commits from the Rev D snapshot through Rev J, including firmware and enclosure work up to `06a3884` |
| `oil-pt-gateway-dash-b62f470.bundle` | 79 original commits through `b62f470`, including the archived designs in the example below |

On the original workstation, use a temporary clone to inspect the earlier designs without changing the current checkout.

```sh
work=$(mktemp -d)
git clone -b main "$HOME/Documents/oil-pt-gateway-dash-b62f470.bundle" "$work/history"
git -C "$work/history" show 0276140:archive/README.md
git -C "$work/history" archive 0276140 archive | tar -x -C "$work"
echo "$work/archive"
```

The source notes use Git’s `revision:path` format. Substitute any file reference in the `git show` command above. Snapshot `0276140` contains both older KiCad projects under `archive/` and the reviewed Rev D PDFs and order ZIPs under `oil-pressure-gateway-placement/`. Earlier SCHEM-18 boards are available at `ea5591b` (Bench A), `b5f8584` (Bench B) and `a243b7d` (Bench C).

For a new order, [regenerate the files from the live project](../pcb/tools/README.md#refresh-the-handoff).
