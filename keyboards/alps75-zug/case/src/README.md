# alps75-zug case — model catalog

Top-mount (sandwich) case for the alps75-zug PCB and `plate-88keys.jscad`, to be printed
by JLC3DP in FDM PA12-CF (carbon-fibre-filled nylon 12, black). Each part is one piece, ~351 x 170 mm. The choice
of process and the order note are in `ORDERING.md`, section 2.

| Model | Output | What it is |
| --- | --- | --- |
| `export_stl.py` (no model script of its own) | `STL/case_top.stl` | Top frame: key opening, 10 insert bosses, 1.0 mm "zug" engraving; its walls run past the plate, which sits in its pocket. The top is flat at the front, ramps up beside R1 and R0 to a back plateau just under the F-row keycap skirts, and the 3 mm panel follows that profile (hollow underneath). 6 arched ribs under the plateau, tied together behind the F-row by a wall with one sound opening per bay, and a rounded inside corner all round, where the panel meets the walls, stiffen it (see "Stiffening ribs"). The only file of the top frame, with the sacrificial tie bars to be cut out before assembly; `assembly.step` shows it without them |
| `case_bottom.py` | `STEP/case_bottom.step` | Bottom tray: 10 counterbored screw bosses rising above its rim to the plate, a rounded inside corner all round where the floor meets the walls, a criss-cross of 2 mm floor ribs with 4 mm of air between them and the PCB and none under the Pico, the opening for the USB plug in the left wall (see "USB opening"), flat bottom |
| `insert_coupon.py` | `STEP/insert_coupon.step` | Practice piece for the heat-set inserts, printed with the case: a 30 × 30 × 15 mm block (JLC3DP's minimum size for PA12-CF) with two facing walls like the top frame's edge and 4 copies of its insert boss, 15 mm apart (same boss, rib, Ø4.0 × 5 mm hole and 3 mm recess below the rim) |
| `plate.py` | `STEP/plate.step` | The plate as a solid, built from `lib/refs.py` (extracted from the .jscad) |
| `plate_drawing.py` | `DXF/plate.dxf` | **Cut file for the plate**: flat pattern of `plate.py`, one `CUT` layer, mm, 1:1, no kerf |
| `export_stl.py` | `STL/case_top.stl`, `STL/case_bottom.stl`, `STL/insert_coupon.stl`, `STL/plate.stl` | **Print files** for the two shells, the insert coupon and the plate (watertight; see below). `case_top.stl` also carries the sacrificial tie bars, to be cut out before assembly (see "Stiffening ribs") |
| `pcb.py` | `STEP/pcb.step` | Reference PCB outline (from the .kicad_pcb), with the Pico, its USB-C receptacle and its two M2 screws and nuts on the back |
| `keycaps.py` | `STEP/keycaps.step` | Reference AEK keycaps; skirt and top heights per row measured from photos (`AEK_ROWS`, ±0.5 mm) |
| `assembly.py` | `STEP/assembly.step` | Everything stacked, for fit checks |

All dimensions live in `lib/case_geom.py`. `lib/refs.py` is generated from the plate and PCB by
`tools/extract_refs.py` (run it with KiCad's Python after changing either), then rebuild:

```bash
PY=~/.venvs/cadgen/bin/python   # cadgen==0.6.4
$PY src/assembly.py              # builds every part it uses
$PY src/insert_coupon.py         # the insert coupon isn't in the assembly
$PY src/plate_drawing.py         # the DXF the cutter gets
$PY src/export_stl.py            # the STLs the print service gets
```

`DXF/plate.dxf` is the file to send to the cutting service: it is the top face of `plate.py`
laid flat, so it carries the same 110 cutouts as `plate-88keys.jscad` (88 switches, 12 stabiliser
pads, 10 Ø3.8 holes), in the same coordinate frame. The Pico needs none: it is on the back of the PCB.
Kerf is left at 0 -- cutting services apply their own compensation.

The STLs in `STL/` come from `export_stl.py`, **not** from a `@stl` door. cadgen's mesher leaves
a few open edges in both shells -- 4 in the top frame, 6 in the bottom case -- at every chord and
angle tolerance, and print services flag that as a non-watertight mesh. build123d's own exporter
tessellates the same solids closed, so the fab STLs are written from there. All four are verified
watertight, with outward normals, no degenerate triangles, and mesh volumes within 0.02% of the
solids they come from. Those are the STEP solids, except for the top frame, which has no STEP of its own:
`case_top.stl` has the sacrificial tie bars (147.3 cm³) and the frame in `assembly.step` doesn't (110.0 cm³). Re-run `export_stl.py`
after any change to `lib/case_geom.py` -- it has no freshness gate, it always rebuilds.

`STL/plate.stl` is there to 3D-print a throwaway test plate (check the switches clip and the
shells close before paying for metal) and for previewing. The file a cutting service wants is
`DXF/plate.dxf`, not this.

## Stack (Z = 0 at the PCB top)

| z (mm) | |
| --- | --- |
| 19.0 | top of the back plateau (behind the F-row), 0.8 mm under the back edge of the F-row skirts (`PLATEAU_Z`) |
| 12.5 → 19.0 | ramp beside R1 and R0 (Y −28.6 → +9.5), about 10° |
| 12.5 | top of the frame at the front and beside R2–R5, 0.4 mm under their skirts (`CASE_TOP_Z`) |
| 9.5 – 12.5 | top panel (3 mm), 5 mm above the plate at the front; it follows the ramp, so under the plateau it is at 16.0 – 19.0 |
| 5.5 – 16.0 | arched ribs under the plateau, and the wall behind the F-row that ties their front ends together (sound openings at 7.5 – 12.0); both stop 1.0 mm above the plate (`PLATEAU_RIB_GAP`) |
| 3.3 – 4.5 | plate (1.2 mm), in a pocket of the top frame; the bottom case's bosses reach up to 3.3 |
| 1.5 | seam between the two shells, 1.8 mm below the plate (`SEAM_BELOW_PLATE`), so a gap there never shows the plate |
| 0 – 2.0 | heads of the Pico's two M2 screws, at least 1.3 mm under the plate |
| -1.6 – 0 | PCB |
| -2.6 – -1.6 | Pico, on the back of the PCB; its screws end at -5.0 |
| -5.8 – -2.6 | the Pico's USB-C receptacle, 1.8 mm above the floor (`PICO_BOTTOM_Z`) |
| -7.95 – -0.45 | USB opening, centred at -4.2 (`USB_CENTER_Z`) |
| -3.1 | screw head seat (`CBORE_TOP_Z`), 1 mm under the step of the bottom bosses (-2.1, 0.5 mm under the PCB); an M3 × 10 from here ends at 6.9, 2.4 mm into the 3.4 mm insert (4.5 – 7.9) |
| -5.6 | top of the floor ribs: 4 mm of air under the PCB (switch pins ~2 mm, diodes ~1.1 mm) |
| -7.6 | floor top, carrying the 2 mm criss-cross ribs (`FLOOR_RIB_H`), except under the Pico |
| -10.6 | bottom of the case (23.1 mm total height at the front, 29.6 mm at the back) |

## USB opening

![Section through the USB opening, seen from the front: a 12 × 7 mm plug body (blue) in the Pico's receptacle](../../pics/case-usb-v0.4-section.png)

The Pico is soldered to the back of the PCB, so its USB-C port sits below the seam and the opening is in the bottom
case only. The top frame has none.

- The opening is 13 × 7.5 mm, for a plug body of at most 12 × 7 mm: 0.5 mm of play at each side, 0.25 mm above and below.
  Its corners are rounded to only 0.5 mm: above 1.25 mm they would touch a square-cornered plug body.
- The receptacle's mouth is 10 mm in from the outside of the wall, so use a cable whose plug body is well over
  10 mm long, or there is nothing left outside to grip.
- The plug reaches 0.1 mm below the floor's top surface. So the cut runs on into the floor, 0.35 mm deep, until 2 mm past the
  receptacle's mouth.
- 2.65 mm of case is left below the opening, and 1.95 mm between its top and the seam.
- Printed floor down, the opening's top edge is a 13 mm bridge. If it sags and the plug rubs, file it.

## Stiffening ribs

JLC3DP's engineering review (2026-12-09) flagged both shells as at high risk of warping: they are long,
flat and frame-like. Nothing short of splitting them makes that flag go away. When the shells are screwed
to the plate, the screws pull out overall bow and twist. The ribs stiffen what the screws can't reach:

- **Top frame:** 6 arched ribs, 2 mm thick, under the back plateau, 2 between each pair of back bosses. They
  run from 1 mm behind the key opening into the back wall, and their feet stop 1.0 mm above the plate, so
  the plate still rests only on the bosses. A wall as thick as the ribs ties their front ends together,
  from the left wall to the right one, flush with the rib ends (y 11.5 – 13.5) and with the same 1.0 mm gap
  above the plate. It stiffens the plateau's free front edge, which spanned 74 mm between ribs around the
  middle bosses, and turns the back rail into a channel with the ribs as bulkheads. Each of its 7 bays has
  one rounded opening (`SOUND_PORT_*`), 4.5 mm tall, 3 mm clear of the ribs, with 4 mm of wall left under the
  panel and 2 mm above the wall's bottom edge, so sound from the cavity under the plateau still reaches the
  key area. The cells behind it stay open at the bottom, so support material (or powder, in MJF) can be taken out. A 2.5 mm rounded fill runs all round the inside corner where the
  panel meets the walls (`PANEL_INNER_FILLET`): along the front, up both side rails with the ramp, and along the back.
- **Bottom case:** a criss-cross of 2 × 2 mm ribs at ±45°, 38 mm apart, from wall to wall. The floor sits
  2 mm lower, so the PCB keeps 4 mm of air above the ribs. A 38 mm
  pitch leaves every rib either well into a boss or at least 5.5 mm clear of it. A 2.5 mm rounded fill runs all
  round the inside corner where the floor meets the walls (`FLOOR_INNER_FILLET`), up to z −5.1.
  There are no ribs under the Pico, whose USB receptacle reaches 0.2 mm below their tops: the pocket (`PICO_POCKET_*`) runs from
  the left wall to 3 mm past the Pico, and 2 mm past it at the front and back. The ribs end square there.
  There are no tall ribs on the inside of the back wall any more: a voxel FE comparison (2026-12-16) found
  that the 5 floor-to-rim ribs that stood there changed twist and lengthwise bow by under 1 % and the warp
  proxies by under 6 %. They only braced the back wall against leaning in or out (×1.1–1.2), and nothing
  loads it that way in use.
- In the four corners of both shells, the corner screw boss and its ribs to both walls already fill the
  corner, so there are no separate corner gussets.
- Every rib has 1 mm rounded roots (`RIB_ROOT_R`).

A voxel FE comparison of the simplified tray (2026-12-09, PA12, scratch study, not in the repo) gave
these stiffness gains over the old 10.9 mm tray: twist ×1.49, lengthwise bow ×1.64, and the floor's middle
×1.20. The 2 mm of extra wall height accounts for most of the twist and bow gain (×1.39 and ×1.57 alone).
Diagonal ribs are the layout that adds stiffness against twist. Ribs along X or Y add almost none. That
comparison is a stiffness comparison: some print warp comes from uneven cooling, which stiffness doesn't fight.
It was done before the rib-free pocket under the Pico and the last 1 mm of depth, and the figures were not recalculated for them.

**Sacrificial tie bars (top frame, print file only: `TIE_BARS = True`).** `_tie_bars()` adds a lattice across the key
opening of `STL/case_top.stl`, to be cut out before assembly (step 1 of "Hardware and assembly").
`assembly.py` and the `case-proto/` test piece build the frame without it
(`make_top_frame(tie_bars=False)`):

- 6 beams, one at each plateau rib's x, from the front wall to the wall behind the F-row;
- a cross-stitch of X-braces between them, `TIE_LATTICE_ROWS` (2) per bay, which carries on through the two end
  bays to the left and right walls. 0 rows leaves only the beams.

Everything is 2 mm thick, from the frame's bottom (z 1.5) to 1 mm under the front lip (z 8.5), and stops 3 mm
short of the walls (room for flush cutters). 18 tabs of 1.2 × 2 mm at z 5.5 – 7.5 hold it: 6 front, 6 back, 3 on
each side. Once they are cut, the lattice drops out of the open bottom in one piece. The stubs sit under the front and side lips
and at the foot of the F-row wall, 1 mm above the plate. The side tabs (y −101, −48, 5) miss the bosses there.

![Top frame with the tie bars and cross-stitch, from above](../../pics/case-tie-bars-v0.3-top.png)
![The same from below, with the cut-off tabs at the walls](../../pics/case-tie-bars-v0.3-underside.png)
![Left end cut away, from below: the tabs to the front, side and F-row walls](../../pics/case-tie-bars-v0.3-left-side.png)

In an FDM print the lattice also holds the frame down: printed upright (wall rim on the bed), its underside lies on
the bed with the rim, which takes the bed contact from 30 to 83 cm².

A voxel FE of the free top frame, with the lattice still in (2026-12-19, scratch study, made for MJF PA12), against no bars:

| | beams only | beams + cross-stitch |
| --- | --- | --- |
| added material | 10.3 cm³ (+9.5 %) | 37.3 cm³ (+35 %) |
| front rail in plan, middle / side spans | ×6.4 / ×3.6 | ×12.9 / ×5.8 |
| front rail sag in Z, middle / side spans | ×1.25 / ×1.12 | ×1.48 / ×1.25 |
| lengthwise bow | ×1.25 | ×1.39 |
| twist | ×1.02 | ×1.15 |
| front rim's Z bow, panel shrinks more than the walls (1.78 mm) | −6 % | −12 % |
| front rim's Z bow, top and bottom shrink more than the middle (1.80 mm) | −22 % | −65 % |
| back rim's Z bow, front and back edges shrink more (0.07 mm) | 0.14 mm | 0.27 mm (worse) |

The warp rows are proxies: an assumed 0.1 % uneven shrink, not a prediction of the real print. Once the lattice is
cut, an elastic frame springs back to its barless shape. It only keeps what the plastic relaxes into while it cools
held in shape. The study had MJF in mind, where a part cools slowly in the powder; an FDM print cools layer by layer on
the bed, so the frame may still spring back some when the lattice is cut out. How much isn't known for either process.

## Hardware and assembly

- 10 × M3 heat-set inserts, 3.4 mm installed length (McMaster-Carr 94459A769; hole Ø4.0 × 5 mm deep),
  pressed into the top frame bosses flush with the boss face. Practise on `insert_coupon` first: its
  4 bosses are copies of the top frame's. Have it printed in the same material, settings and orientation
  as the top frame (rim down), because the fit of the insert depends on them: JLC3DP quotes ±0.4 mm on FDM
  holes, and they tend to come out small. The insert's pilot is Ø3.91. If it won't start in the hole, open
  the holes up with a 4.0 mm drill, turned by hand.
- 10 × M3 × 10 socket-head cap screws (ISO 4762, McMaster-Carr 91292A113), from underneath. They reach
  2.4 mm into the inserts. An M3 × 12 also fits and uses the insert's full length (it ends at 8.9,
  0.6 mm short of the hole bottom); an M3 × 14 would bottom out.
- Rubber feet of your choice, at least 2 mm tall so a slightly warped floor doesn't rock (the bottom is flat, no recesses).

1. Cut the tie bars out of the top frame, before any electronics go near it. From the open underside, snip the 18 tabs with
   flush cutters in the 3 mm gap between the lattice and the walls; don't twist or snap them off. The lattice drops out
   in one piece.
   - The 12 stubs at the front and sides stay hidden under the lips and need no sanding.
   - Trim the 6 stubs at the wall behind the F-row to under 1 mm: that wall is only 1 mm behind the edge of the opening,
     so longer ones would show.
   - If you file anything, wear an N95/FFP2 mask and gloves and wet the part: carbon-fibre dust irritates and can
     conduct. Clean the frame before going on.
   - Don't sand the visible faces: they turn fuzzy and grey.
2. Screw the Pico to the back of the PCB and solder it first: once the plate is on, it covers the two screw heads. Then solder
   the switches to the plate + PCB as usual.
3. **Check the holes before pressing any insert in** (see "If the holes don't line up"). Lay the top frame face-down on a
   towel, keycaps off, and drop the plate + PCB into it switches-first, with the F-row at the frame's raised back. The Pico
   then faces you. The frame has no USB opening to line up with. The plate sits in the frame's pocket on the 10 boss
   faces. Centre it, so any error is split between both ends.
4. Take the plate + PCB out, press the inserts in, then put it back.
5. With no USB cable plugged in, lower the bottom case onto it, its USB opening at the Pico's port, and drive the
   screws through the bottom case and the plate into the inserts.
   The plate is clamped between the two sets of bosses and the shells close on the seam below it.
6. Plug the USB cable in through the opening. The opening is closed all round, so unplug the cable before you take the
   bottom case off again.

The bezel has no BOOTSEL hole: flash via the firmware's bootloader keycode (e.g. QMK `QK_BOOT` or Bootmagic).
If the Pico is ever unresponsive, unplug it, take the bottom case off and press BOOTSEL while plugging it back in: the button faces
the floor, on the back of the PCB.

The engraving uses macOS's system Arial Black (`/System/Library/Fonts/Supplemental/Arial Black.ttf`,
`ENGRAVE_FONT` in `lib/case_geom.py`). It is not in the repo because it can't be redistributed;
point `ENGRAVE_FONT` at a local copy to build on another machine.

### If the holes don't line up

The inserts set where the screws are, so the spacing of the top frame's holes has to match the plate's. JLC3DP quotes
±0.4 % on long FDM parts: up to 0.74 mm at the corner holes with the plate centred. The plate's Ø3.8 holes take 0.4 mm,
i.e. ~0.24 %. The 1 mm gap between plate and walls (`PLATE_GAP`) lets the plate drop in, but does nothing for the holes.

Correct the plastic, not the plate: once the switches are soldered, drilling it would drop steel chips on the PCB.

- **Top frame.** With the plate in and centred, look through its Ø3.8 holes at the Ø4.0 insert holes. A crescent of boss face
  up to 0.3 mm wide is within the play. If it is wider, mark the centre of the plate's hole on the boss, take the
  plate out, file the insert hole towards the mark and press the insert in there. At the worst case it
  moves 0.34 mm, which leaves 1.3 mm of boss around the knurls.
- **Bottom case.** Its Ø3.6 holes take 0.3 mm. If a screw binds, open that hole up to at most Ø4.0.
- **Bosses beside the PCB.** The two middle bosses on the left and right (y −34.2) have 0.5 mm to the PCB's edge, which is
  gone if the case prints 0.3 % small. If one touches, shave the boss, not the PCB.

Do all of this away from the electronics: carbon-fibre dust can conduct.
