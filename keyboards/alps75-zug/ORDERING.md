# alps75-zug v0.3 — ordering from JLC (aluminium case)

This is the `alps75-zug-alu` branch: the case is **CNC-machined from 6061-T6 aluminium** instead of
3D-printed. The PCB and plate orders are the same as on `alps75-zug` (both already placed).

Three orders, all under the same JLCPCB account, independent of each other:

| What | Where | Upload | Status (2026-10-03) |
| --- | --- | --- | --- |
| PCB + 88 diodes assembled | [jlcpcb.com](https://jlcpcb.com) | `fab/alps75-zug-gerbers.zip`, then `fab/alps75-zug-bom-jlc.csv` + `fab/alps75-zug-cpl-jlc.csv` | **Ordered:** 5 PCBs with assembly |
| Case: top frame + bottom case, CNC-machined 6061-T6 | [jlccnc.com](https://jlccnc.com/cnc-machining) — CNC Machining | `case/STEP/case_top.step` + `case/PDF/case_top.pdf` (its thread drawing), `case/STEP/case_bottom.step` | Not ordered yet, **no quote yet** |
| Plate (1.2 mm sheet metal) | [jlccnc.com](https://jlccnc.com) — Sheet Metal | `case/STEP/plate.step` (+ `case/DXF/plate.dxf` as the 2D reference) | **Ordered:** 1 plate |

The PCB and plate orders fix the v0.3 board and plate files. Only the case can still change before it's
ordered (see the risks below).

v0.3 changes the case (3 mm of air under the PCB instead of 10, the seam between the shells moved 1.8 mm
below the plate so the plate sits hidden in a pocket of the top frame, and a top frame 1 mm taller that ramps
up beside the number and F-rows to a back plateau under the F-row keycap skirts), the plate's 10 M3 holes
(Ø3.8 instead of Ø3.2, to absorb print error in a printed case) and, on the PCB, only the F.Silk legend,
which now reads "alps75-zug - v0.3 - 2026". The PCB's copper, outline and drills, and the rest of the plate,
are unchanged from v0.2.

The aluminium case keeps the printed one's shape and stack, with these changes for machining: M3 threads
tapped into the top frame instead of heat-set inserts, and M3 × 12 screws instead of M3 × 10; 2.5 mm walls,
panel and floor instead of 3 mm, and 0.3 mm from the plate to the wall instead of 0.5 mm; the USB opening
split into a notch in each shell, open at the seam; bosses merged into the walls with R3 fillets instead of
ribs; flat pocket ceilings under the ramp and the plateau; R2 key-opening corners; a 0.4 mm engraving.

## Before uploading — checked 2026-09-30 (PCB, plate) and 2026-12-09 (case)

- **PCB (re-exported 2026-09-27 for the v0.3 legend):** `fab/export.sh` rerun on a copy of the board
  reproduces every committed gerber and drill file (only the creation-date lines differ), and the BOM
  and CPL byte for byte. DRC: 0 errors, 0 unconnected, 0 schematic-parity issues, 4 cosmetic
  silkscreen warnings (see `fab/README.md`).
  If the board changes, rerun `fab/export.sh` first.
- **Case (checked 2026-12-09, aluminium):** `case_top.step` and `case_bottom.step` are one valid, closed solid
  each (`cadgen step inspect validate`: PASS), and the assembly with the plate, PCB and keycaps has no
  interpenetration (`cadgen step inspect interfere STEP/assembly.step --tolerance 0.01`: PASS).
  Top frame 348.56 × 167.77 × 17.50 mm (11.0 mm at the front, 17.5 mm at the back plateau), 91.37 cm³;
  bottom case 348.56 × 167.77 × 10.40 mm (to the boss tops; its rim is 8.60 mm tall), 163.30 cm³.
  **Weights in 6061 (2.70 g/cm³): 247 g + 441 g = 688 g**, plus the 45.18 cm³ stainless plate (~360 g).
  Measured on the solids: the plate has 0.300 mm to the wall on all four sides; the PCB is 0.50 mm from the
  bottom case; the tap drills end at z 10.95, 1.55 mm under the front bezel's top; the counterbore seats are at
  z −3.0; each USB notch spans y 16.35–29.35, z 1.5–6.8 (top) and −2.2–1.5 (bottom); the engraving is 0.4 mm deep.
  After any change to `case/src/lib/case_geom.py`, rebuild with `case/src/assembly.py` (see `case/src/README.md`).
- **Top frame drawing (checked 2026-12-16):** `case/PDF/case_top.pdf` is one A3 page. Its 10 holes are the
  STEP's: the metal left over each drill point, measured on `case_top.step`, is 1.55 at H1–H6 and 8.05 at
  H7–H10, as the hole table says. Rerun `case/src/case_top_drawing.py` with the STEP whenever the case changes.
- **Plate:** `plate.step` is one solid, 342.963 × 162.168 × 1.200 mm, and `plate.dxf` has the same
  111 cutouts: 88 switches, 12 stabiliser slots, 10 Ø3.8 M3 holes and the BOOTSEL opening. Narrowest
  cutout: the 2.67 mm stabiliser slots (JLCCNC minimum: 1 mm); narrowest web: 1.88 mm, between the USB
  notch and the BOOTSEL cutout (the M3 holes keep 2.1 mm to the plate edge).

## 1. PCB + assembly — jlcpcb.com

1. **Order now → Add gerber file** → `fab/alps75-zug-gerbers.zip`. The viewer should show a
   328.01 × 147.22 mm board with the Pico tab top-left.
2. Base options: **2 layers, 1.6 mm, FR-4**. Colour and surface finish are free choices. Everything else
   as detected.
3. **PCB Assembly → on.** PCBA type **Economic** (limit 470 × 500 mm, the board fits),
   assembly side **Bottom**, quantity the minimum offered, **Confirm parts placement: yes**.
4. Upload **`fab/alps75-zug-bom-jlc.csv`** (BOM) and **`fab/alps75-zug-cpl-jlc.csv`** (CPL).
   Expect one line: 88 × 1N4148WL, LCSC C108804 (Extended part: one feeder fee).
   U1 (Pico) and the switches have no LCSC number, so they're left out — correct, you solder those.
5. In the placement preview, **check the diode polarity** on one of D1–D17 and one of D18–D88: the
   cathode band must sit on pad 1 (the bar on the B.Silk outline). Details in `fab/README.md`.
6. Approve the placement when JLCPCB asks (step 3's "confirm" option), before they solder.

## 2. Case — jlccnc.com (CNC machining)

1. **CNC Machining → Upload** `case/STEP/case_top.step` and `case/STEP/case_bottom.step`, one part each,
   quantity 1. Upload the **STEP files, not the STLs**: a machinist programs from the exact surfaces, and a
   mesh loses the hole and corner geometry. Both parts are 348.6 × 167.8 mm (JLCCNC lists 1100 × 600 × 500 mm
   as its CNC limit).
   **For `case_top`, also upload `case/PDF/case_top.pdf` as its 2D drawing.** JLCCNC reads the geometry from
   the STEP but threads, tolerances and finish masking only from a drawing ("strictly based on the 2D
   drawing"); the STEP holds each tapped hole only as its Ø2.5 tap drill, so without the PDF the 10 holes
   come back untapped. The PDF shares the STEP's name, as JLCCNC asks. `case_bottom` has no threads and needs
   no drawing.
2. **Material: aluminium 6061-T6.**
3. **Finish: bead blast, then anodize** (type II; the colour is a free choice). The top frame's notes are on
   its drawing; repeat them in the order remarks, and add the bottom case's ESD pad there (it has no drawing):
   - **mask the 10 tapped holes** in the top frame (or tap them after anodizing), so the threads stay to size
     and the screws make bare-metal contact (drawing note 4);
   - **leave one masked, unanodized ESD pad** on the bottom case: about 6 × 10 mm on the top face of the floor
     at x −18…−12, y 2…12 (the case frame of `case/src/README.md`: just in front of the USB opening, between
     the left wall and the PCB's edge). A short lead from there to the Pico's GND or the USB shield grounds the
     case; anodizing is an insulator, so without it the case floats;
   - **break all sharp edges C0.2–0.3**; the seam faces (z 1.5) and the boss faces that clamp the plate stay
     flat, only their edges are broken.
4. **Threads: select "Threads – YES"** for `case_top` (JLCCNC: "Please check Threads-YES when selecting
   machining parameters"), with the drawing attached, and "Threads – NO" for `case_bottom`. Where the drawing
   and the order page disagree, the order page wins. Also select the tightest tolerance the drawing calls for
   (±0.02, the seam face to the boss faces; it may raise the price): JLCCNC applies it only to the features the
   drawing marks, and ISO 2768-m everywhere else.
5. **Price: not quoted yet.** Expect very roughly **$250–600 for the pair** (6061, ~350 × 170 mm stock,
   two setups per part, bead blast + anodize), before shipping. Most of it is stock and machining time for the
   two pockets; get a real quote before committing to this variant.

### Machining notes

The top frame's are on its drawing, `case/PDF/case_top.pdf` (generated by `case/src/case_top_drawing.py`
from `lib/case_geom.py`, so rerun it after changing the case). It locates the holes from the part's outer
faces, which a machinist can probe: datum A the left outer face, B the front outer face, C the boss faces.
H1–H4 are the front row, H5/H6 the middle of the side walls, H7–H10 the back row, each left to right; every
hole is 6.80 from the nearest side and front/back faces (X 6.80 / 118.45 / 230.11 / 341.76 from A, Y 6.80 /
83.88 / 160.97 from B).

Units mm; coordinates in the case frame (X/Y the plate frame, Z = 0 at the PCB top). Material 6061-T6.
General tolerances ISO 2768-m, except where noted.

- **Top frame, `case_top.step` — 10 tapped holes, M3 × 0.5-6H,** at the 10 plate-hole positions
  (`lib/refs.py`: x −15.082 / 96.573 / 208.227 / 319.882, y −111.263 / −34.179 / 42.905), drilled up from
  the boss faces at z 4.5 (the faces that clamp the plate, machined from the seam side):
  - tap drill **Ø2.5, 5.7 deep** to full diameter (118° point, tip 6.45 from the face, z 10.95);
  - **thread 5.0 deep min**, full thread (z 4.5–9.5). Only 0.7 mm of runout is left for the tap: use a
    bottoming tap or thread-mill. Don't drill deeper: at the 6 front and side bosses (H1–H6) the top surface
    is 8.0 above the boss face, and 1.55 mm of metal is left over the drill point (H7–H10, under the plateau:
    8.05).
  - JLCCNC's [threaded hole guideline](https://jlccnc.com/help/article/Threaded-Hole-Guideline) recommends
    leaving half the diameter (1.5 mm) unthreaded at the bottom of a blind hole; this leaves 0.7 to the
    drill's full diameter (1.45 to its point). The drawing says so (note 3) and asks for a bottoming tap or
    a thread mill. If JLCCNC pushes back, the way out keeps the drill and the M3 × 12: a 4.2 mm thread
    (1.5 of runout) and the head seat 0.8 mm deeper, at z −3.8, for 3.7 mm (1.2 × D) engaged
    (`THREAD_DEPTH` 4.2 and `SCREW_ENGAGEMENT` 3.7 in `lib/case_geom.py`; its asserts still pass).
- **Bottom case, `case_bottom.step` — 10 × Ø3.4 through**, counterbored **Ø6.5 × 4.1 deep** from the bottom
  face (seat at z −3.0), for ISO 4762 M3 heads.
- **Fits that matter:** the plate pocket in the top frame, 343.56 × 162.77 (R4.3 corners), for the 342.96 ×
  162.17 laser-cut plate: hold it to ±0.1 (tighter than 2768-m's ±0.3 at this length). The plate is clamped
  between the top frame's boss faces and the bottom case's boss tops while the shells meet at the seam:
  top frame seam face → boss faces **3.00**, bottom case seam face → boss tops **1.80**, hold both to ±0.02.
- **Inside corners:** pockets R3 (Ø6 end mill, up to 15 mm deep under the plateau), key opening R2 (Ø4),
  engraving R0.3 (Ø0.6, 0.4 deep). Each part machines from its two faces only (2 setups); the USB notch in
  each shell is open at the seam face.

## 3. Plate — jlccnc.com (Sheet Metal)

1. **Sheet Metal → Upload** `case/STEP/plate.step`; add `case/DXF/plate.dxf` as the 2D drawing if the
   form asks for one. Process: **laser cutting only**, no bends.
2. **Thickness 1.2 mm** (what `plate-88keys.jscad` is drawn for: Alps SKCM cutouts). Material — recommended: **stainless 304**,
   no finish needed and it won't rust. Alternatives: cold-rolled steel (SPCC) + powder coat, or
   aluminium 5052 (lighter, softer).
3. No kerf compensation is baked into the files — JLCCNC applies its own (cutting tolerance ± 0.1 mm).

## Risks to decide on before paying

- **Price.** No quote yet; the $250–600 above is an estimate. A machined case costs several times the
  printed one (`alps75-zug` branch).
- **Plate thickness vs the seam.** The shells meet at the seam exactly when the plate is 1.20 mm thick. The
  plate is a stainless sheet with its own thickness tolerance: thicker, and the seam stays open by the
  difference; thinner, and the plate rattles between the bosses. Measure the delivered plate before ordering
  the case. A rubber washer under the plate at each screw (lower the bottom bosses to suit) or a deliberate
  seam gap would make one contact the only hard stop.
- **Plate side clearance: 0.3 mm a side** (`PLATE_GAP`). The plate is laser-cut to ±0.1 mm (JLCCNC); with the
  pocket held to ±0.1 it always fits. The screws, not the walls, locate the plate: the Ø3.8 plate holes leave
  0.4 mm of play round each M3 screw, far more than machining error.
- **Threads in aluminium.** Don't overtighten (a 2.5 mm hex key by hand is plenty). A stripped hole can be
  repaired with an M3 wire thread insert (Helicoil).
- **Hollow sound.** A hollow metal case under a steel plate can ring. A 1 mm foam sheet on the floor is an
  option (the switch pins take ~2 of the 3 mm under the PCB).

## Not from JLC

Raspberry Pi Pico, 88 Alps SKCM / Matias switches, Alps AEK stabilisers, keycaps,
10 × M3 × 12 socket-head screws (ISO 4762), rubber feet, a micro-USB cable, a short wire (ground lead from
the Pico's GND to the ESD pad).

Fasteners:

- **No inserts.** The top frame's 10 bosses are tapped M3 × 0.5 straight into the case: thread 5.0 mm deep
  from the boss face (z 4.5–9.5), Ø2.5 tap drill 5.7 mm deep to its full diameter (10.2), 10.95 at its point.
  The front bosses keep 1.55 mm of metal between the drill point and the top surface (12.5).
- **Screws: M3 × 12** socket head, ISO 4762 / DIN 912, stainless (e.g. McMaster-Carr
  [91292A114](https://www.mcmaster.com/91292A114/): head Ø5.5 × 3 mm, fits the Ø6.5 counterbore).
  From the head seat (z −3.0) the tip ends at z 9.0: **4.5 mm (1.5 × D) of thread engaged**, 0.5 mm short of
  the end of the full thread and 1.2 mm short of the drill's full-diameter bottom; the head sits 1.1 mm inside
  the counterbore. The M3 × 10 bought for the printed case (McMaster-Carr 91292A113) would reach only 2.5 mm
  into the thread; don't use M3 × 14, which runs into the drill's runout.

## Sources

[JLCPCB PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) ·
[JLCCNC CNC machining](https://jlccnc.com/cnc-machining) (6061, bead blasting, anodizing, 1100 × 600 × 500 mm limit) ·
[JLCCNC CNC ordering guidelines](https://jlccnc.com/help/article/cnc-machining-ordering-guidelines) (threads, tolerances and finish masking come only from the 2D drawing; .pdf/.dwg/.dxf; "Threads-YES") ·
[JLCCNC threaded hole guideline](https://jlccnc.com/help/article/Threaded-Hole-Guideline) (model the tap drill, not the thread) ·
[JLCCNC sheet metal](https://jlccnc.com/sheet-metal-fabrication) ·
[JLCCNC sheet-metal ordering](https://jlccnc.com/help/article/how-to-place-a-sheet-metal-order)
