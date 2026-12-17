# alps75-zug case — model catalog

Top-mount (sandwich) case for the alps75-zug PCB and `plate-88keys.jscad`, **CNC-machined from
6061-T6 aluminium**, bead-blasted and anodized (branch `alps75-zug-alu`; the `alps75-zug` branch has
the 3D-printed version). Each shell is one piece, 348.6 × 167.8 mm, machined in two setups: from its
top face and from its bottom face (see [Machining](#machining)). How to order it: `../../ORDERING.md`.

| Model | Output | What it is |
| --- | --- | --- |
| `case_top.py` | `STEP/case_top.step` | Top frame: key opening, 10 bosses tapped M3 and merged into the walls beside them (R3 fillets, no ribs), 0.4 mm "zug" engraving; its walls run past the plate, which sits in its pocket, and its left wall has the upper 5.3 mm of the 13 × 9 mm USB opening as a notch open at the seam. The top is flat at the front, ramps up beside R1 and R0 to a back plateau just under the F-row keycap skirts, and underneath it is hollowed in flat pocket levels (2.5 mm under the top at the front and under the plateau; the ramp's sides and a lip along the key opening's back edge are solid) |
| `case_bottom.py` | `STEP/case_bottom.step` | Bottom tray: 10 counterbored screw bosses merged into its walls and rising above its rim to the plate, 3 mm air gap under the PCB, 2.5 mm floor, flat bottom; its left wall has the lower 3.7 mm of the USB opening as a notch open at the seam |
| `plate.py` | `STEP/plate.step` | The plate as a solid, built from `lib/refs.py` (extracted from the .jscad) |
| `plate_drawing.py` | `DXF/plate.dxf` | **Cut file for the plate**: flat pattern of `plate.py`, one `CUT` layer, mm, 1:1, no kerf |
| `case_top_drawing.py` | `PDF/case_top.pdf` | **2D drawing for the top frame's CNC order** (A3): the 10 tapped holes H1–H10 located from the outer faces, a 5:1 section of one hole, the thread, masking, edge and tolerance notes. JLCCNC takes threads only from a drawing; the STEP models each as its Ø2.5 tap drill. Printed to PDF by headless Google Chrome |
| `export_stl.py` | `STL/case_top.stl`, `STL/case_bottom.stl`, `STL/plate.stl` | Meshes of the two shells and the plate, for previews and test prints (watertight; see below). The machinist gets the STEP files |
| `pcb.py` | `STEP/pcb.step` | Reference PCB outline + Pico (from the .kicad_pcb) |
| `keycaps.py` | `STEP/keycaps.step` | Reference AEK keycaps; skirt and top heights per row measured from photos (`AEK_ROWS`, ±0.5 mm) |
| `assembly.py` | `STEP/assembly.step` | Everything stacked, for fit checks |

All dimensions live in `lib/case_geom.py`. `lib/refs.py` is generated from the plate and PCB by
`tools/extract_refs.py` (run it with KiCad's Python after changing either), then rebuild:

```bash
PY=~/.venvs/cadgen/bin/python   # cadgen==0.6.4
$PY src/assembly.py              # builds every part it uses
$PY src/plate_drawing.py         # the DXF the cutter gets
$PY src/case_top_drawing.py      # the top frame's thread drawing (needs Google Chrome); rerun after case_geom.py changes
$PY src/export_stl.py            # the preview / test-print STLs
```

`DXF/plate.dxf` is the file to send to the cutting service: it is the top face of `plate.py`
laid flat, so it carries the same 88 switch cutouts, 12 stabiliser pads, 10 Ø3.8 holes, the
BOOTSEL cutout and the USB edge notch as `plate-88keys.jscad`, in the same coordinate frame.
Kerf is left at 0 -- cutting services apply their own compensation.

The STLs in `STL/` come from `export_stl.py`, **not** from a `@stl` door. cadgen's mesher leaves
a few open edges in both shells -- 4 in the top frame, 6 in the bottom case -- at every chord and
angle tolerance, and print services flag that as a non-watertight mesh. build123d's own exporter
tessellates the same solids closed, so the STLs are written from there. All three are verified
watertight, with outward normals, no degenerate triangles, and mesh volumes within 0.02% of the
STEP solids'. Re-run `export_stl.py` after any change to `lib/case_geom.py`
-- it has no freshness gate, it always rebuilds.

`STL/plate.stl` is there to 3D-print a throwaway test plate (check the switches clip and the
shells close before paying for metal) and for previewing. The file a cutting service wants is
`DXF/plate.dxf`, not this.

## Stack (Z = 0 at the PCB top)

| z (mm) | |
| --- | --- |
| 19.0 | top of the back plateau (behind the F-row), 0.8 mm under the back edge of the F-row skirts (`PLATEAU_Z`) |
| 16.5 – 19.0 | top panel under the plateau (2.5 mm), over a flat pocket that starts 2.5 mm behind the key opening (`PLATEAU_POCKET_Z`); the lip in front of it reaches down to 10.0 |
| 12.5 → 19.0 | ramp beside R1 and R0 (Y −28.6 → +9.5), about 10° |
| 12.5 | top of the frame at the front and beside R2–R5, 0.4 mm under their skirts (`CASE_TOP_Z`) |
| 10.0 – 12.5 | top panel (2.5 mm), 5.5 mm above the plate at the front; the pocket ceiling stays at 10.0 under the ramp, so the ramp's sides are solid |
| 4.5 – 9.5 | M3 thread tapped into each top boss from its face (5.0 mm); the Ø2.5 tap drill goes on to 10.2 at full diameter and 10.95 at its point, 1.55 mm under the 12.5 top surface at the front bosses |
| 3.3 – 4.5 | plate (1.2 mm), in a pocket of the top frame with 0.3 mm to its wall all round; the bottom case's bosses reach up to 3.3 |
| 1.5 | seam between the two shells, 1.8 mm below the plate (`SEAM_BELOW_PLATE`), so a gap there never shows the plate |
| -1.6 – 0 | PCB |
| -3.0 | screw head seat (`CBORE_TOP_Z`), 0.9 mm under the step of the bottom bosses (-2.1, 0.5 mm under the PCB); an M3 × 12 from here ends at 9.0: 4.5 mm (1.5 × D) in the thread, 0.5 mm short of its end |
| -4.6 | floor top: 3 mm of air under the PCB (switch pins ~2 mm, diodes ~1.1 mm) |
| -7.1 | bottom of the case, under a 2.5 mm floor (19.6 mm total height at the front, 26.1 mm at the back) |

## Machining

Every hidden face is flat and every pocket is cut from a face of the part, so each shell machines in
two setups, with 3D surfacing only on the visible top:

| Part | From the seam face | From the other face |
| --- | --- | --- |
| Top frame | plate pocket (z 1.5 → 4.5); pocket round the 10 boss lugs up to 10.0; pocket under the plateau up to 16.5; 10 tapped holes from the boss faces; the USB notch (1.5 → 6.8) | the top surface (flat front, ramp and plateau with their R20 bends); R2.5 outer top edge; key opening (R2 corners, R0.8 top edge); "zug" engraving |
| Bottom case | boss tops (3.3) and rim (1.5); pocket round the Ø6 upper lugs down to the bosses' step (−2.1); pocket round the Ø10 lower lugs down to the floor (−4.6); the USB notch (1.5 → −2.2) | the flat bottom and its R1.5 edge; 10 × Ø3.4 through holes with Ø6.5 counterbores to −3.0 |

- **Inside vertical corners:** pockets R3 (Ø6 end mill; the deepest corners are 15 mm under the seam face,
  under the plateau), key opening R2 (Ø4; up to 9 mm deep at the lip), engraving R0.3 (Ø0.6; 0.4 mm deep).
  Each boss near a wall (all 10) is merged into it as a lug, so no slot narrower than a cutter is left.
- **Thinnest metal:** the 0.9 mm ring of counterbore ceiling under each bottom boss's step (it carries no
  load: the screw head bears inside Ø5.5), the 1.3 mm wall of the Ø6 upper bosses round their Ø3.4 holes,
  1.55 mm between the front tap drills' points and the top surface, and 2.1 mm of panel under the
  engraving. Walls, panel and floor are 2.5 mm.
- **Weight** (STEP volume × 2.70 g/cm³): top frame 91.37 cm³ = 247 g, bottom case 163.30 cm³ = 441 g,
  688 g for the pair, before the steel plate.
- **Future option, not modelled:** a brass weight. The floor is only 2.5 mm, so it would mean a thicker
  floor (`FLOOR_T`) with a flat pocket in the bottom face for a brass plate screwed in from below.

## Hardware and assembly

- No inserts: the 10 top-frame bosses are tapped M3 × 0.5, 5.0 mm deep (Ø2.5 tap drill, 5.7 mm deep).
- 10 × M3 × 12 socket-head cap screws (ISO 4762, e.g. McMaster-Carr 91292A114), from underneath. They
  reach 4.5 mm into the thread and end 0.5 mm short of its end. An M3 × 10 only reaches 2.5 mm in; an
  M3 × 14 runs past the thread into the drill's runout.
- Rubber feet of your choice (the bottom is flat, no recesses).
- A short ground lead from the Pico's GND (or the USB shield) to the unanodized pad on the bottom
  case's floor (`ORDERING.md`, "Machining notes"): anodizing insulates, so without it the case floats.

1. Solder switches to the plate + PCB as usual.
2. Lay the top frame face-down on a towel, keycaps off, and drop the plate + PCB into it switches-first, with
   the Pico's USB connector at the frame's USB opening. The plate sits in the frame's pocket on the 10 boss faces.
3. Lower the bottom case onto it and drive the screws through the bottom case and the plate into the top frame's threads.
   The plate is clamped between the two sets of bosses and the shells close on the seam below it.

The bezel has no BOOTSEL hole: flash via the firmware's bootloader keycode (e.g. QMK `QK_BOOT` or Bootmagic).
If the Pico is ever unresponsive, open the case and press BOOTSEL through the plate's cutout.

The engraving uses macOS's system Arial Black (`/System/Library/Fonts/Supplemental/Arial Black.ttf`,
`ENGRAVE_FONT` in `lib/case_geom.py`). It is not in the repo because it can't be redistributed;
point `ENGRAVE_FONT` at a local copy to build on another machine.
