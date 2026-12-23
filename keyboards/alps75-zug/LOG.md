# alps75-zug project log

One entry per day with a high-level decision, a change of direction or a milestone. Days with only small edits are left out.
**↪** marks a change of direction.

## August 2026: scoping

**Aug 30: project start**
- Goal: a one-off, daily-driver 75 % ANSI keyboard with vintage Alps switches salvaged from Apple boards, taken all the way
  to a finished build.
- The plan carried over from claude.ai: fork the Manta75 PCB, add an RP2040, reuse the KBD75 V2 case.
- ↪ Reopened everything except the switches and donor boards. Dropped the KBD75 V2 case for a custom one, designed last
  (layout, then PCB and plate, then case).
- Fixed the baseline: USB-C, no LEDs, QMK + VIA, one diode per switch. Layout: 84 keys, close to the Keychron K2 HE.

## September 2026: three PCB approaches, then v0.1 to v0.3

**Sep 1: PCB base chosen**
- ↪ Fork Quanta75 instead of Manta75: it already has an RP2040 on the board, with parts JLCPCB can assemble.
- No volume knob; Delete stays top right. Case in polycarbonate.

**Sep 2: Quanta75 adaptation starts**
- Swapped the Cherry MX footprints for Alps. 37 of 81 switches appeared to collide with existing traces.

**Sep 3: false alarm**
- Paused the work and looked at expanding an Alps 60 % PCB instead. Rejected: no RP2040, and more to redo.
- The collisions came from mistakes in the footprint swap, not from Alps switches. Fixed, and stayed with Quanta75.

**Sep 5: one branch**
- Merged all the work into a single long-lived branch, `alps75-zug`.

**Sep 7: second approach, own PCB**
- ↪ Dropped the Quanta75 fork. Generated the layout, plate and PCB with editor.keyboard-tools.xyz.
- ↪ The layout now follows the Apple Extended Keyboard (AEK), with 88 keys, instead of the K2 HE.
- The plate's `.jscad` file became the source for the board outline and mounting holes (applied to the PCB on Sep 8).

**Sep 15: bare RP2040**
- Added an RP2040 chip to the schematic and wired the matrix to it. Its flash, crystal, power and USB were still to do.

**Sep 17: first case**
- Labelled the design v0.1 and tried generating a case with the text-to-cad plugin.

**Sep 18: third approach, restart from scratch**
- ↪ Started over, for two reasons: the AEK's F-row switches are rotated 90°, and a Raspberry Pi Pico is much simpler than a
  bare RP2040.
- ↪ Closed the GitHub issues used for planning. Decisions live in the repo from here on.
- The Pico was first planned under the PCB, then moved to the front the same day to shorten the column traces.
  **v0.4 reverses this.**

**Sep 19: v0.1 complete on paper**
- Finished routing, with the columns entering through the F-row.
- Case: two shells clamping the plate, M3 screws into heat-set inserts, "zug" engraved. No BOOTSEL hole: flashing goes through a key combo.
- Wrote the QMK/VIA firmware and exported the first fabrication files.

**Sep 20: review**
- Tagged v0.1 and prepared a post asking for design feedback on Discord.

**Sep 26: v0.2, ready for JLC**
- Shrank the PCB, plate and case.
- JLCPCB to solder the 88 diodes; the Pico and switches by hand.
- ↪ Added ground fills on both sides, after deciding against them on Sep 19.
- Started v0.3: air under the PCB cut from 10 mm to 3 mm.
- ↪ Case material: printed nylon (MJF PA12) recommended, no longer polycarbonate or ABS.

**Sep 27: v0.3**
- Bumped the board to v0.3 and made a left-third slice of the case for test prints at home.

**Sep 30: v0.3 frozen**
- Widened the plate's screw holes from 3.2 to 3.8 mm to absorb case print error. Tagged v0.3.

## October 2026: first hardware

**Oct 3: ordered**
- Recorded the order of 5 PCBs with diodes assembled and 1 plate. The case was held back.

**Oct 7: case review**
- Reviewed the case design and listed the fit problems to fix before ordering it.

**Oct 11: first flash fails**
- Set the USB ID to `BE27:5A75`. Neither the soldered Pico nor a spare showed up on the laptop.

**Oct 17: the board works**
- The cause was the cable: these USB-C Pico clones don't work with a C-to-C cable. Flashed over USB-A to C.
- Several columns were dead because of bad solder joints on the Pico. Resoldered them; column 10 was still being chased at
  the end of the day.

**Oct 18: seam redesign** (committed Oct 19)
- ↪ The test print showed the plate's edge between the shells. The plate now sits hidden inside the top frame, with the seam
  below it.
- Added a practice piece for the heat-set inserts.

## November 2026: case shape

**Nov 21: sloped top**
- ↪ With real keycaps on, the number row and F-row stood too high above the flat case. The top frame now ramps up to a raised
  back section, and is 1 mm taller overall.

**Nov 22: smaller test print**
- Cut the test slice from the left third to the left quarter.

## December 2026: warping, failures, v0.4

**Dec 7: case uploaded to JLC3DP**
- Thickened the spots flagged as under 0.8 mm.

**Dec 8: fasteners**
- Bought the inserts and M3 × 10 screws from McMaster-Carr, and adjusted the case to fit them.

**Dec 9: warping warning**
- JLC flagged both shells as likely to warp. Decided to add stiffening ribs and a 2 mm deeper bottom case, and resubmit.
- Side track: designed a machined aluminium version, estimated (not quoted) at $250–600. It is still on its own branch,
  `alps75-zug-alu`, and was never merged.

**Dec 16: second warping warning**
- Rounded the inside corners and added a wall behind the F-row. Removed the bottom case's back ribs, which did almost nothing.
- Considered FDM printing; the advice was to stay with MJF nylon.
- Finished the aluminium branch's thread drawing.

**Dec 17: tie bars**
- Added optional bars across the key opening, to hold the frame while it prints and be cut out afterwards.

**Dec 19: first column failure, and a new case material**
- F14 and Left (column 14) stopped registering reliably. Fixed with one wire to column 13 and a remap in VIA.
- ↪ Case process changed from MJF nylon to FDM carbon-fibre nylon (PA12-CF), with the tie bars built into the print file.

**Dec 20: second column failure**
- Column 12 (F12, `=`, `]`, Fn) went dead. The suspect joint is between the PCB and the plate, out of reach.
- Decided to give the plate more room in the case (0.5 to 1 mm per side), in case the print shrinks. Committed Dec 23.

**Dec 23: v0.4**
- ↪ Stopped trying to repair the v0.3 board. The leading suspect, not proven, is that plugging in USB cracks the Pico's joints.
- ↪ Moved the Pico to the back of the PCB, held by two screws, so its joints can be reached.
- Every key is labelled on the PCB, and the case is 1 mm deeper. The v0.3 plate still fits.

## Where it stands (Dec 23)

- **Built:** one v0.3 board, with column 14 rewired and column 12 dead.
- **Designed, not ordered:** the v0.4 PCB and case. Both wait on the "Before ordering" checks in `HARDWARE.md`.
