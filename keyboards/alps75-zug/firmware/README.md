# alps75-zug firmware

QMK keyboard definition for the alps75-zug, with VIA support.

```
firmware/
├── keyboards/alps75_zug/
│   ├── keyboard.json                     matrix, pins, USB IDs, layout geometry
│   ├── readme.md                          QMK's per-keyboard readme
│   └── keymaps/
│       ├── default/keymap.c              base + Fn, plain QMK
│       └── zug/{keymap.c,rules.mk}       same keymap, VIA_ENABLE = yes
├── via/alps75-zug.json                   VIA v3 definition (sideload into usevia.app)
└── tools/
    ├── extract_matrix.py                 derives the matrix from the KiCad schematic
    ├── check_definition.py               asserts the definition still matches it
    └── link_into_qmk.sh                  symlinks this keyboard into your QMK clone
```

## Hardware summary

This firmware is for **PCB rev 0.4**, with the Pico on the back of the board.

| | |
|---|---|
| MCU | Raspberry Pi Pico-compatible RP2040, USB-C clone (Shutao), no headers |
| Matrix | 6 rows × 17 columns, 88 keys |
| Columns | `GP0`–`GP16` |
| Rows | `GP22`, `GP21`, `GP20`, `GP19`, `GP18`, `GP17` (rows 0–5) |
| Diodes | `COL2ROW` — column → switch → diode anode, cathode → row |
| USB | VID `0xBE27`, PID `0x5A75` |

The VID/PID pair is self-assigned. There is no registry for hobby boards; it
only has to be unique among the boards you own, and VIA uses it to match this
definition to the connected keyboard.

### Older boards: rev 0.1–0.3

Rev 0.1–0.3 boards wire the rows the other way round: `GP17`–`GP22` for rows 0–5.
The last firmware source that matches them is commit `a04f761`. Build from that
commit for those boards. **Don't flash a rev 0.4 build onto them**, or a rev 0.1–0.3
build onto a rev 0.4 board: the keys register from the wrong row.

If you did, hold the **left Ctrl** key while plugging in. With the rows reversed,
that is the key Bootmagic reads, so it gets you back into the bootloader.

## Setup

QMK finds keyboards only under `$QMK_HOME/keyboards` — an *external userspace*
holds keymaps, not new keyboard definitions. So the definition lives here and is
symlinked into the QMK clone:

```sh
qmk setup                                  # clones qmk_firmware, installs the toolchain
sh tools/link_into_qmk.sh                  # symlink + lint
```

Everything the build produces — `.build/`, the `.uf2` — stays inside
`$QMK_HOME`. Nothing is written back into this repository.

## Build

```sh
qmk compile -kb alps75_zug -km zug         # VIA-enabled; or -km default
```

The keymap is called `zug` rather than `via` on purpose: `qmk lint` rejects any
keymap literally named `via` or `vial` (`lib/python/qmk/cli/lint.py`, upstream
keeps those out of the main tree). The name has no effect on the build — what
turns VIA on is `VIA_ENABLE = yes` in `keymaps/zug/rules.mk`.

## Flash

### First flash

The Pico has no QMK on it yet, so the key combos below don't work. Use the
BOOTSEL button:

1. Unplug the Pico.
2. Hold **BOOTSEL**, plug the Pico into the computer, release BOOTSEL.
   A drive named `RPI-RP2` appears. (A brand-new Pico often does this by itself.)
3. Build: `qmk compile -kb alps75_zug -km zug`.
4. Copy `$QMK_HOME/alps75_zug_zug.uf2` onto the `RPI-RP2` drive.
5. Wait. The Pico reboots by itself and the drive disappears. Don't press anything.

`qmk flash -kb alps75_zug -km zug` does steps 3 and 4: run it, then do step 2.

### Later flashes

The case has **no BOOTSEL hole**, so with the case closed there are two ways into
the bootloader:

- **Fn + Esc** — `QK_BOOT` on layer 1. `Fn` is the 1u key right of the right
  Option, between it and the left arrow.
- **Hold Esc while plugging in** — Bootmagic, works even if the keymap is broken.
  It also **clears the saved VIA settings**, so export them from VIA first
  (**Save + Load** in the Configure tab).

Either one mounts the Pico as `RPI-RP2`; copy the `.uf2` onto it.

The Pico is on the back of the PCB, so you can also press its physical BOOTSEL
button from the back once the bottom case is off. It is not reachable through the
plate. If you flash a keymap that removes both escape hatches above, getting back
in means taking the bottom case off.

## VIA

`via/alps75-zug.json` is not part of the QMK build. To use it:

1. Flash the `zug` keymap.
2. Open <https://usevia.app>, go to Settings and enable **Show Design tab**.
3. In the **Design** tab, load `via/alps75-zug.json`.
4. The board appears under **Configure** and is remappable live.

The definition is sideloaded per browser profile; it is not uploaded anywhere.
Submitting it to [the-via/keyboards](https://github.com/the-via/keyboards) would
make it load automatically, but that is only worth doing if you share the design.

## Keeping it honest

`keyboard.json` and the VIA definition were generated from the schematic, not
typed by hand. To prove they still agree with it:

```sh
python3 tools/check_definition.py
```

It re-exports the netlist from `alps75-zug.kicad_sch` with `kicad-cli`, rebuilds
the matrix from scratch, and compares pins, diode direction, all 88 layout
entries, the VIA positions, and the keycode count in every layer. Run it after
any change to the schematic, the KLE layout or the definition. Requires
`kicad-cli` on `PATH` (KiCad 7+).

To see the derived matrix on its own:

```sh
python3 tools/extract_matrix.py [--json]
```

## Note on the F row

The 17 F-row keys carry `rotation_angle: -90` in the KLE layout: the *switches*
are rotated, as they are on the AEK/AEK II donor boards, so the plate cutouts and
PCB footprints are turned 90°. Each is still a 1u key rotated about its own
centre, so its position and size are unchanged and the firmware layout needs no
rotation of its own.

## Not yet verified

The firmware has run on a rev 0.3 board, with that revision's row order. The rev
0.4 pin map has **not** run on hardware: `qmk lint --strict` passes, both keymaps
compile and the pins match the schematic, and that is all. Once the Pico is
soldered, check continuity and test all 88 positions before the switches go in
(see `TEST.md` in the project root).
