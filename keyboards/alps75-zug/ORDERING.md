# alps75-zug v0.3 — ordering from JLC

Three orders, all under the same JLCPCB account, independent of each other:

| What | Where | Upload | Status (2026-10-03) |
| --- | --- | --- | --- |
| PCB + 88 diodes assembled | [jlcpcb.com](https://jlcpcb.com) | `fab/alps75-zug-gerbers.zip`, then `fab/alps75-zug-bom-jlc.csv` + `fab/alps75-zug-cpl-jlc.csv` | **Ordered:** 5 PCBs with assembly |
| Case: top frame + bottom case (+ insert practice coupon) | [jlc3dp.com](https://jlc3dp.com) | `case/STL/case_top.stl`, `case/STL/case_bottom.stl`, `case/STL/insert_coupon.stl` | Not ordered yet (2026-12-19). Process chosen: FDM, PA12-CF |
| Plate (1.2 mm sheet metal) | [jlccnc.com](https://jlccnc.com) — Sheet Metal | `case/STEP/plate.step` (+ `case/DXF/plate.dxf` as the 2D reference) | **Ordered:** 1 plate |

The PCB and plate orders fix the v0.3 board and plate files. Only the case can still change before it's
ordered (see the risks below).

v0.3 changes the case (3 mm of air under the PCB instead of 10, a 1.0 mm deep "zug" engraving
instead of 0.6 mm, the seam between the shells moved 1.8 mm below the plate so the plate sits hidden
in a pocket of the top frame, and a top frame 1 mm taller that ramps up beside the number and F-rows to a
back plateau under the F-row keycap skirts, and stiffening ribs, a wall behind the F-row and rounded inside corners against print warping in both shells,
with the bottom case 2 mm deeper to fit its floor ribs, and sacrificial tie bars in the top frame's print file), the plate's 10 M3 holes (Ø3.8 instead of Ø3.2, to absorb print error in the case)
and, on the PCB, only the F.Silk legend, which now reads "alps75-zug - v0.3 - 2026".
The PCB's copper, outline and drills, and the rest of the plate, are unchanged from v0.2.

## Before uploading — checked 2026-09-30

- **PCB (re-exported 2026-09-27 for the v0.3 legend):** `fab/export.sh` rerun on a copy of the board
  reproduces every committed gerber and drill file (only the creation-date lines differ), and the BOM
  and CPL byte for byte. DRC: 0 errors, 0 unconnected, 0 schematic-parity issues, 4 cosmetic
  silkscreen warnings (see `fab/README.md`).
  If the board changes, rerun `fab/export.sh` first.
- **Case (re-checked 2026-12-20, after widening the gap around the plate and the bottom case's screw holes):** all three STLs are one watertight solid each (0 non-manifold edges):
  top 350.96 × 170.17 × 17.50 mm (11.0 mm at the front, 17.5 mm at the back plateau), bottom 350.96 × 170.17 × 12.90 mm
  (to the boss tops; its rim is 11.10 mm tall), insert coupon 30.00 × 30.00 × 15.00 mm. Volumes: top 147.1 cm³
  with the tie bars (109.7 cm³ once they are cut out), bottom 220.4 cm³, coupon 8.8 cm³. The "zug" engraving is 1.0 mm
  deep, which meets JLC3DP's minimum for engraved detail (0.8 mm resin/nylon, 1.0 mm FDM).
  No wall is under 0.8 mm, the limit behind JLC3DP's "< 0.8mm wall thickness detected" upload warning: a dense ray-cast
  thickness scan of each STL and horizontal sections every 1–2 mm found none (2026-12-07; rerun on 2026-12-08 around
  the raised screw bosses: the thinnest wall there is the 1.0 mm counterbore ceiling). The two spots that triggered the warning
  are fixed: the counterbore ceilings under the bottom bosses' step, and the sharp inside notches of the engraving.
  Rerun on 2026-12-09 with the ribs (ray-cast scan, ~15 000 / ~23 000 valid samples): thinnest 1.50 mm in the top frame
  (a ridge between two engraved strokes) and 1.30 mm in the bottom case (the upper boss walls, unchanged).
  The scan wasn't rerun for the 2026-12-16 changes: the inside-corner fillets only add material in corners,
  and the new wall is 2 mm thick everywhere, with 2 mm or more of wall around its sound openings. Nor for the tie bars and
  the coupon: the lattice is 2 mm thick and its tabs 1.2 mm, and the coupon's thinnest walls are the 2 mm around its insert holes.
  For FDM, JLC3DP recommends walls of 1.6 mm and takes 1.2 mm at least. The thinnest upright walls are the 1.2 mm tie
  tabs, which get cut off, and the upper boss walls of the bottom case (1.2 mm since the 2026-12-20 change to Ø3.6 screw holes, 1.3 mm before). The 1.0 mm counterbore ceilings lie flat.
  After any change to `case/src/lib/case_geom.py`, rebuild with `case/src/export_stl.py` (see `case/src/README.md`).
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

## 2. Case — jlc3dp.com

1. **3D Printing → Upload** `case/STL/case_top.stl`, `case/STL/case_bottom.stl` and `case/STL/insert_coupon.stl`
   (one part per file, mm). The coupon is a 30 × 30 × 15 mm block with 4 copies of the top frame's insert bosses, to
   practise pressing inserts in before doing the real ones. Order it in the same material and settings as the top
   frame, printed the same way up (rim down): the fit of the inserts depends on all three. Its size is JLC3DP's
   minimum for PA12-CF, so don't scale or trim it. `case_top.stl` carries a lattice of sacrificial tie bars across the key
   opening, which you cut out before assembly (see `case/src/README.md`, "Hardware and assembly").
2. **Process / material — chosen: FDM → PA12-CF** (carbon-fibre-filled nylon 12; black is the only colour).
   | Process | Fits 351 × 170 mm? | Heat-set inserts | Surface |
   | --- | --- | --- | --- |
   | **FDM PA12-CF** (chosen) | yes (max 580 × 480 × 480 mm) | yes | layer lines, "slightly smoother to the touch than ABS, ASA, PLA" (JLC3DP); support marks where supports touch |
   | MJF PA12 (alternative) | yes (max 370 × 276 mm) | yes, melt in well | fine grain, no support marks |
   | FDM ABS (fallback) | yes (max 580 × 480 mm) | yes | visible layer lines; warps more and is less stiff than PA12-CF |
   | SLA resin | yes (max 780 × 780 mm) | **no** — resin doesn't melt; they'd have to be glued in | smoothest |
   | SLS nylon | **no** — max 350 × 350 mm | — | — |

   PA12-CF is over twice as stiff as ABS (flexural modulus 3532 against 1530 MPa); its heat deflection
   temperature is 105 °C.
   Filling a plastic with carbon fibre generally makes it warp less in FDM; that is common FDM experience, not a
   JLC3DP figure.
   Other FDM materials (JLC3DP's pages, 2026-12-19): PLA-P, TPU and PEBA (250 × 250 × 300 mm) and ABS-ESD
   (250 × 250 × 250 mm) are too small. For ASA the pages disagree (580 × 480 or 250 × 250 mm). PC-ABS, PPA-CF, PLA-C
   and PEKK have no published size.
3. **Order note.** Paste this in:
   > case_top: the lattice in the key opening is part of the model, not support material. Please leave it in. Print this
   > part rim down (open side on the bed), so that supports and their marks stay on hidden faces, and keep the
   > 10 insert holes free of support. insert_coupon: same orientation (rim down), material and settings as case_top,
   > holes free of support. case_bottom: print floor down.
4. **Check before paying:**
   - **Bottom case height.** JLC3DP's PA12-CF page asks for parts of at least 30 × 30 × 15 mm, its design guideline
     for 30 × 30 × 10 mm. The bottom case is 12.9 mm tall, under the stricter figure: ask JLC3DP to confirm they take it.
   - **Surcharges.** Parts with a longest side of 250 mm or more cost from $8 extra each, so both shells do. "Numerous
     thin supports" and hollow structures cost from $8 more, which the tie bars in the top frame might trigger.
5. **Threaded-insert service: don't select it.** It needs ≥ 3 mm of wall around each insert and a flat
   ≥ 14 × 14 mm around it; the top-frame bosses have 2 mm (Ø8 around a Ø4 hole). Press the 10 inserts in
   yourself with a soldering iron (Ø4.0 × 5 mm holes, for the McMaster-Carr 94459A769 inserts below).

## 3. Plate — jlccnc.com (Sheet Metal)

1. **Sheet Metal → Upload** `case/STEP/plate.step`; add `case/DXF/plate.dxf` as the 2D drawing if the
   form asks for one. Process: **laser cutting only**, no bends.
2. **Thickness 1.2 mm** (what `plate-88keys.jscad` is drawn for: Alps SKCM cutouts). Material — recommended: **stainless 304**,
   no finish needed and it won't rust. Alternatives: cold-rolled steel (SPCC) + powder coat, or
   aluminium 5052 (lighter, softer).
3. No kerf compensation is baked into the files — JLCCNC applies its own (cutting tolerance ± 0.1 mm).

## Risks to decide on before paying

- **Printed-case tolerance vs the metal plate.** JLC3DP quotes ± 0.3 mm within 100 mm and ± 0.4 % above for FDM:
  up to ± 1.4 mm over the case's 345 mm inner width. Typical prints do better than the quoted limit, but it
  isn't guaranteed.
  - **Screw holes.** The inserts in the top frame set where the screws are. The plate's Ø3.8 holes leave 0.4 mm of play per
    side around an M3 screw, so they absorb about 0.8 mm (0.24 %) of error in the spacing across the 335 mm between the end
    holes. Beyond that, the end inserts have to be set where the plate's holes are, so check before pressing any in: see
    "If the holes don't line up" in `case/src/README.md`. Don't force a screw, and don't drill the plate once the switches
    are soldered.
    The bottom case's own holes are Ø3.6 (Ø3.4 until 2026-12-20), because JLC3DP quotes ± 0.4 mm on FDM holes and they
    generally come out small. If a screw still binds there, open the hole up by hand, to Ø4.0 at most. The Ø4.0 insert holes
    can be tight too: use a 4.0 mm drill, and try the insert coupon first.
  - **Side clearance.** The plate has 1.0 mm to the wall on each side (0.5 until 2026-12-20; `PLATE_GAP` in
    `case/src/lib/case_geom.py`). The worst case takes 0.69 mm of it, so the plate still drops in.
- **Warping.** JLC3DP's engineering review (2026-12-09, repeated on 2026-12-16 after the ribs) flags both shells as at high risk of deformation
  and warping: they are long, flat and frame-like. The stiffening ribs (see `case/src/README.md`) reduce the
  effect, but the flag comes from the size of the parts and won't go away. Both reviews predate the choice of FDM
  PA12-CF. Carbon fibre should help against warping, and the tie bars hold the top frame's long opening while it
  prints, but the frame may still spring back some when they are cut out. To go ahead you accept the risk:
  warping is then no grounds for a reprint. In use, the 10 screws pull each shell against the steel plate and
  PCB, which takes out most overall bow and twist. What can stay is an uneven seam between screws and a floor
  that rocks on the desk, so use rubber feet at least 2 mm tall.

## Not from JLC

Raspberry Pi Pico, 88 Alps SKCM / Matias switches, Alps AEK stabilisers, keycaps, 10 × M3 heat-set
inserts, 10 × M3 × 10 socket-head screws (ISO 4762), rubber feet, a micro-USB cable.

Fasteners, **ordered from McMaster-Carr** (recorded 2026-12-08):

- **Inserts: [94459A769](https://www.mcmaster.com/94459A769/)**, heat-set inserts for plastic, standard
  profile, brass, M3 × 0.5, **3.4 mm installed length**, max hole Ø4.0 mm. The top-frame
  holes are Ø4.0 × 5 mm deep, so a pressed insert fills z 4.5–7.9 and leaves 1.6 mm below the hole
  bottom for the displaced plastic.
- **Screws: [91292A113](https://www.mcmaster.com/91292A113/)**, M3 × 10, 18-8 stainless, socket head
  (DIN 912 / ISO 4762: head Ø5.5 × 3 mm, fits the Ø6.5 counterbore), fully threaded. From the head seat
  (z −3.1) the tip ends at z 6.9: **2.4 mm of thread in the 3.4 mm insert**, about 4 turns past the tip
  chamfer. The seat can't go higher: the counterbore is wider than the boss allowed beside the PCB edge,
  so it has to stay under the board. If a screw ever strips or feels soft, M3 × 12
  ([91292A114](https://www.mcmaster.com/91292A114/)) fits the same case and uses the insert's full length
  (tip at z 8.9, 0.6 mm short of the hole bottom). Don't use M3 × 14: it bottoms out.
- **Checked against McMaster's CAD models (2026-12-08):**
  - The insert is 3.43 mm long, with knurls of Ø4.72 (at the mouth end) and Ø4.49, and a smooth Ø3.91 pilot at the
    leading end, so the Ø4.0 hole guides it. The Ø8 boss keeps 1.6 mm of plastic outside the knurls. Pressed flush,
    it pushes aside about 5 mm³ of plastic; the empty 1.6 mm well beyond it holds about 20 mm³.
  - The screw is 10.0 mm under the head, with a Ø5.5 × 3.0 mm head, a 2.5 mm hex socket and a 0.5 mm tip chamfer. Its
    head sits 1.5 mm inside the counterbore, and it has 1.9 mm of full thread in the insert.
  - Placed in the case, neither part touches the bottom case or the plate. The screw clears every hole.

## Sources

[JLCPCB PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) ·
[JLC3DP design guidelines](https://jlc3dp.com/help/article/3d-printing-design-guideline) ·
[JLC3DP PA12-CF](https://jlc3dp.com/help/article/PA12-CF-Plastic) ·
[JLC3DP special charges](https://jlc3dp.com/help/article/218-3D-Printing-Special-Charges-Case) ·
[JLC3DP threaded-insert service](https://jlc3dp.com/help/article/threaded-insert-service) ·
[JLCCNC sheet metal](https://jlccnc.com/sheet-metal-fabrication) ·
[JLCCNC sheet-metal ordering](https://jlccnc.com/help/article/how-to-place-a-sheet-metal-order)
