# v0.4 hardware reference: the Pico and how it is mounted

From v0.4 the Pico sits on the back of the PCB, USB still facing left. Two M2 screws hold its far end (the end away
from the USB port). Its pins are soldered to the PCB as before.

**Why.** On the built v0.3 board, COL14 and then COL12 stopped working after some days of use. Both passed tests before
assembly. The leading suspect is cracked solder joints at Pico pins 19 and 16, from repeated USB plugging. **This is not
proven.** On v0.3 those joints are between the PCB and the plate, so they can't be resoldered. On v0.4 they face the
bottom case and can be.

## The Pico

Shutao RP2040 clone with USB-C, no headers (Amazon ASIN B0GXBCZZXP, part 14217ST-1). **It has no published
dimensions.** The design treats its footprint as the official Pico's. Photos of the spare board (2026-12-23),
scaled from the 2.54 mm pin pitch, support that. The photo measurements are good to about 0.3 mm.

### Values the design uses

| Item | Design value | Source and uncertainty |
| --- | --- | --- |
| Board length × width | 51.0 × 21.0 mm | Official Pico datasheet. Photos of the clone agree |
| Board thickness | 1.0 mm | Official Pico datasheet. Clone photos: about 1.0–1.1 |
| Pins | 2 × 20 castellated, official order | Official Pico datasheet. Clone photos agree |
| Mounting holes | 4 × Ø2.1 | Official Pico datasheet (± 0.05). Clone photos: about Ø2.0 |
| Hole spacing, along × across | 47.0 × 11.4 mm, centred | Official Pico datasheet. Clone photos: 46.7–46.9 × 11.4–11.5 |
| USB-C receptacle height above the Pico | 3.2 mm | Clone photos only: about 3.0–3.3. It sits on the surface, not sunk in |
| USB-C receptacle overhang past the board end | 1.5 mm | Clone photos only: about 1.3–1.7 |
| USB-C receptacle width | 8.94 mm | The usual USB-C receptacle size. Not measured; used to check the photo scale |

### What the official datasheet says

Checked on 2026-12-23 against the
[Pico datasheet](https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf) (RP-008307-DS-3). Page numbers are the ones
printed on the page. It describes the official Pico, **not the clone**.

| Value | Datasheet | Page |
| --- | --- | --- |
| Board | 51 × 21 mm, 1 mm thick | 6 |
| Mounting holes | 4 × 2.1 mm ± 0.05 | 6 |
| Hole spacing across | 11.4 mm (4.8 mm in from each long edge) | 6, drawing |
| Hole spacing along | Not printed. 2 mm from the USB end to the hole centres; 51 − 2 × 2 = 47 | 6, drawing |
| Pin pitch, row spacing, first to last pin | 2.54, 17.78, 48.26 mm | 6, drawing |
| Ring around each mounting hole | Ø3.8 (our reading of the drawing) | 6, drawing |
| USB overhang | 1.3 mm typical, **micro-USB** | 6, drawing |

The official Pico has a micro-USB port. The datasheet therefore says nothing about the clone's USB-C height, width or
overhang.

### Where the holes are, measured from the pins

Official positions, on the Pico itself. Use these at the bench with calipers.

| From | To the centre of a far-end hole |
| --- | --- |
| The far end of the board | 2.0 mm |
| The centre of pin 20 (or 21), along the board | 0.63 mm towards the USB end |
| The line through that row's pin holes | 3.19 mm towards the middle of the board |
| The centre of pin 20 (or 21), in a straight line | 3.25 mm |
| The other far-end hole | 11.4 mm (inside edges 9.3 mm, outside edges 13.5 mm, for Ø2.1 holes) |

Pin 1 and pin 40 are 1.37 mm from the USB end. Pin 20 and pin 21 are 1.37 mm from the far end.

### Where it goes on the PCB

KiCad coordinates: board mm, Y down. The Pico's centre is at (68.7497, 108.4), the same as v0.3.

| Item | Position |
| --- | --- |
| Pads of pins 1 and 40 | x 44.62 |
| Pads of pins 20 and 21 | x 92.88 |
| Pads of pins 1–20 (back edge of the keyboard) | y 98.71 |
| Pads of pins 21–40 (F-row edge) | y 118.09 |
| Screw holes, 2 × Ø2.2 unplated | (92.25, 102.70) and (92.25, 114.10) |

The PCB pads are long, so their centres are 19.38 mm apart across the board, not 17.78 mm like the Pico's pin holes.
From a pin 20 or 21 **pad** centre, the screw hole is 0.63 mm towards the USB end and 3.99 mm inwards.

## Fasteners

**Far end only:**

- 2 × M2 × 5 steel screws. The head must be at most Ø3.8 × 2.0 mm. An M2 socket-head screw (ISO 4762) is that size.
  Many pan heads are Ø4 and too wide.
- 2 × M2 nylon nuts. Plain nuts, not the taller locking ones.

The heads sit on the front of the PCB, under the plate. The nuts sit on the Pico, facing the bottom case.

| Height check | mm |
| --- | --- |
| Gap from PCB top to plate | 3.3, so a 2.0 head leaves 1.3 |
| Screw length used by PCB (1.6) + Pico (1.0) + nut (about 1.6, not measured) | 4.2 of 5 |
| Screw sticking out past the nut | about 0.8 |
| Screw tip to case floor | 2.6 |

**Nothing holds the USB end except the solder joints.**

- No screws there. The receptacle's side is only about 1.2 mm from each hole centre (11.4 / 2 − 8.94 / 2). An M2 head
  needs 1.9 mm, and an M2 nut at least 2.0 mm. Those holes stay empty.
- No adhesive on the Pico.
- No silicone washers. They squash, so the Pico could still move and load the joints.
- Nothing goes between the Pico and the PCB. The Pico must sit flat on the PCB for soldering.

So plugging in can still load the joints at pins 1–3 and 38–40. The 20-cycle test below looks for that, and those
joints can be resoldered.

## Heights

Z is measured from the top surface of the PCB. Negative is towards the bottom case. These are design values.

| Item | z (mm) |
| --- | --- |
| Plate underside | +3.3 |
| PCB top | 0 |
| PCB underside | −1.6 |
| Pico's outer face | −2.6 |
| Screw tips | −5.0 |
| Top of the USB receptacle (its lowest point) | −5.8 |
| USB opening in the bottom case, 13 × 7.5 mm, centred at −4.2 | −7.95 to −0.45 |
| Case floor (1 mm lower than v0.3) | −7.6 |
| Case bottom (1 mm lower than v0.3) | −10.6 |

There is 1.8 mm between the receptacle and the floor. Without the extra 1 mm there would be 0.8 mm. That could all be
used up by the measuring error (0.3), the print tolerance (0.3), the PCB thickness tolerance (0.16) and solder under the
Pico (0.1). The case would then press on the USB port.

## Before ordering

Do all of this before ordering the v0.4 PCB or case. You need the spare Pico, calipers and the USB cable you will use.

- [ ] **Print the back of the v0.4 PCB at 1:1.** From the project folder, once the v0.4 board is in it:

  ```sh
  kicad-cli pcb export pdf --mode-single --mirror --black-and-white -l B.Mask,Edge.Cuts -o /tmp/back-1to1.pdf alps75-zug.kicad_pcb
  ```

  Print at 100 % ("actual size"), not "fit to page". The picture is mirrored on purpose: it is the board seen from the
  back, so the Pico's tab is at the top **right**. It shows only the pads, the holes (solid dots) and the board edge.
  The page is A3. On smaller paper, use tiling and keep the Pico's corner in one piece.
- [ ] **Check the print's scale.** From the centre of pad 1 to the centre of pad 20 must measure 48.3 mm.
- [ ] **Lay the spare Pico on the print**, USB port up and pointing right. Pin 1 is then at the top right.
  - [ ] Both pin rows line up with all 40 pads. About 0.8 mm of pad shows past each long edge.
  - [ ] Black shows through both far-end holes, centred on the two printed Ø2.2 dots.
- [ ] **Measure the two far-end holes with calipers**, using the table "Where the holes are". The screws have only about
  0.2 mm of play, which is hard to judge by eye. If a hole is off by more than that, stop: the PCB holes need to move.
- [ ] **Look at the underside of the spare Pico.** Nothing may stick out, or it won't sit flat. Check the USB-C
  connector's metal legs in particular. The PCB footprint's clearance holes were drawn for the official micro-USB
  connector, and the clone's legs may be elsewhere.
- [ ] **Look around the far-end holes on the Pico's parts side** (where the USB port is). A nut is 4 mm across the
  flats and about 4.6 mm across the corners. It must not rest on any part.
  The nut's corners also come within about 0.1 mm of the solder pads of pins 20, 21 and the three debug pads.
- [ ] **Measure the USB-C plug body** (the plastic part of the cable end): at most 12 mm wide and 7 mm tall. The opening
  leaves only 0.25 mm above and below a 7 mm body, less than the print tolerance (0.3 mm), so 6.5 mm or less is safer.
  The body must also be well over 10 mm long: the port is 10 mm in from the outside of the case.

## Build order

1. **Fit the two screws and nuts first, then solder the Pico.** Push the screws through from the front of the PCB, put
   the Pico on the back, and fit the nuts. Tighten gently, just until the Pico is flat on the PCB. Then solder all 40
   pins. Keep the iron off the nylon nuts, especially at pins 20 and 21. Pin 23 (GND) needs more heat than the others:
   it joins the ground copper directly.
2. **Know that the screw heads can't be reached once the plate is on.** To remove the Pico later, cut the nylon nuts off
   from the back. The screws stay trapped in the PCB. You also have to unsolder all the pins.
3. **Test the bare board.**
   - Check every pin for continuity, from the Pico's own pin to the PCB pad.
   - Check neighbouring pins for shorts.
   - Flash the v0.4 firmware. **v0.3 firmware does not work on this board** (the rows are in a different order).
   - Test all 88 switch positions with tweezers. This needs a temporary test build: see "Full matrix test" in
     `TEST.md`. With the normal build VIA's Test Matrix stays blank, even on a good board.
4. **Plug and unplug the USB cable 20 times**, then test all 88 positions again.
5. **Only then fit the plate and switches.** Test again before closing the case.
6. **Close the case with no cable plugged in.** The USB opening is closed all round, so a plugged-in cable is in the way.
7. **Then plug in a short USB cable and leave it in**, so the wear falls on the cable's other end. Unplug it before you
   take the bottom case off.
