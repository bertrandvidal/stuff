# alps75-zug — fab outputs

Generated from `alps75-zug.kicad_pcb` (v0.4) with KiCad 10.0.6 (`kicad-cli`).
Regenerate with `./export.sh`.

To be ordered from **JLCPCB**, which also assembles the 88 diodes on the back. The Pico
(on the back too, since v0.4) and the switches are soldered by hand.

## What to upload

1. **`alps75-zug-gerbers.zip`** — the PCB. 12 files, flat at the archive root:
   9 gerbers, 2 Excellon drill files, 1 gerber job file.
2. At the PCB Assembly step: **`alps75-zug-bom-jlc.csv`** (BOM) and
   **`alps75-zug-cpl-jlc.csv`** (CPL / pick-and-place). Both are written by
   `jlc_assembly.py`, which `export.sh` runs.

## PCB order parameters

| | |
|---|---|
| Size | 328.01 × 147.22 mm |
| Layers | 2 |
| Thickness | 1.6 mm |
| Units | mm, absolute origin |
| Gerber format | X2, 4.6 precision |
| Drill | Excellon, metric, decimal, PTH and NPTH in separate files |

The outline is **not a plain rectangle** — the main body is 328.01 × 123 mm with a
61.8 × 24.2 mm tab on the top left carrying the Pico, on the back, and the USB port. Corners are
1 mm rounded. The profile is a single closed contour.

Holes: 317 plated (176 × 1.5 mm switch pins, 141 × 0.3 mm vias: 17 for routing,
124 GND stitching) and 6 unplated (2 × 1.85 mm and 2 × 2.2 mm under the Pico's USB
port, 2 × 2.2 mm for the Pico's M2 screws). All vias are tented.

Every gerber carries X2 `FileFunction` attributes, so JLCPCB / PCBWay / OSHPark
detect the layers automatically and the filename convention does not matter.

## GND pour

Both copper layers carry a GND pour (the Pico's GND net, `Net-(U1-GND-Pad13)`):
0.3 mm clearance, thermal reliefs on the Pico's GND pads, island removal: always.

The Pico is on the back, so the B.Cu pour reaches its GND pads directly. Nothing
else on F.Cu is GND, so the F.Cu pour is grounded only through vias. Without them
it would be a floating copper plane, and KiCad 10 would still keep it: island
removal leaves a pour in place when no part of it connects, and DRC only warns
about it (isolated copper). 124 stitching vias, one per key unit where both sides
have room, tie the two pours together. Two would be enough to ground F.Cu (the
column traces cut it into a main sheet and a small piece above the Esc switch);
the rest keep every part of it within about a key unit of the back pour. They are
kept off the Pico and the diodes.

Pad 23 joins the pour solidly, without thermal relief: the row traces leave room
for only one spoke. It takes more heat to solder than the other GND pads.

F.Cu has no copper within 2.5 mm of the centres of the two screw holes (rule areas
on the board), because steel screw heads sit there.

GND covers 89% of F.Cu and 87% of B.Cu; the only copper dropped is 4 pieces of
at most 4.0 mm², where no via fits.

`ground_pour.py` added the pours and vias. It edits the board, so `export.sh`
doesn't run it: rerun it after rerouting (it replaces its previous pours and
vias), then rerun `export.sh`. It needs KiCad's own Python:

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 ground_pour.py

## Key labels

Every switch has its key's name on F.Silk, and its width if it is wider than 1u
(for example `Tab` / `1.5u`). The switch covers the label once it is fitted.

`key_labels.py` wrote them, looking each switch up by its matrix position in the
schematic. Like `ground_pour.py`, it edits the board, needs KiCad's own Python and
isn't run by `export.sh`. Rerun it after moving a switch or changing the matrix or
the KLE layout. It replaces its previous labels, so running it twice changes nothing.

## Design rules

The board is checked against JLCPCB's 2-layer limits: `../alps75-zug.kicad_dru`
holds the ones Board Setup doesn't already cover (PTH annular ring, NPTH size,
hole-to-hole, silkscreen text), and KiCad applies it in every DRC.

## PCB Assembly (the 88 diodes)

| | |
|---|---|
| PCBA type | Economic |
| Assembly side | **Bottom** |
| PCBA qty | the minimum JLCPCB allows (the other boards stay bare) |
| Parts | 88 × 1N4148WL, SOD-123F, LCSC **C108804** (Extended: one $3 feeder fee) |
| Tooling holes / edge rails | shouldn't be needed — the closest diode is 5.4 mm from the edge |
| Confirm parts placement | **yes** — you approve the placement before JLCPCB solders anything |

Only symbols with an `LCSC` field are in the BOM/CPL: the Pico (U1) and the
switches have none. To swap the part (e.g. C108804 out of stock), change the
`LCSC` field on the 88 diodes in the schematic, update the PCB from the
schematic, and rerun `./export.sh`. C81598 (1N4148W, SOD-123, Basic) also
solders onto these SOD-123F pads.

The Pico's footprint has no solder paste openings. It is on the same side as the
diodes, so JLCPCB could otherwise leave solder on its pads, and it has to sit
flush on the board to be soldered by hand.

**Check the diode polarity in JLCPCB's placement preview.** The cathode band
must sit on pad 1 — the pad on the ROW net, marked by the bar on the B.Silk
outline. Look at one of each: **D1–D17** (F-row, CPL rotation 0°) and
**D18–D88** (CPL rotation 90°). Bottom-side rotations are written as
180° − KiCad's rotation because JLCPCB does not mirror bottom parts;
`jlc_assembly.py` explains it, and the CPL has been checked against the B.Cu
gerber's pad attributes (every cathode on pin 1).

## Files not in the zip (review only)

- `drc.json` — DRC result, with the zones refilled first: 0 errors, 0 unconnected,
  4 warnings. All four are the same cosmetic thing: the U1 (Pico) silkscreen
  outline sits 0.11 mm past the left board edge and gets clipped. Safe to fab.
  It also has 7 schematic-parity items, all on U1 (6 row nets and the footprint name),
  because the board was updated before the schematic. Rerun `./export.sh` once the
  schematic has the v0.4 pin map: there must be none left before ordering.
- `drill-report.txt` — hole count per tool size.
- `*-drl_map.gbr` — human-readable drill maps. Deliberately kept out of the zip;
  some fab uploaders try to read them as an extra copper layer.
