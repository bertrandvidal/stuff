# alps75-zug

A 75% Alps-mount keyboard built around a Raspberry Pi Pico, designed to be
rebuilt from an Apple Extended Keyboard II: AEK switches, AEK caps and AEK
plate-mount stabilisers on a new PCB, plate and 3D-printed case.

* Keyboard Maintainer: [bertrandvidal](https://github.com/bertrandvidal)
* Hardware Supported: alps75-zug PCB rev 0.4, Raspberry Pi Pico-compatible RP2040, USB-C clone
* Hardware Availability: self-built, see the project repository

88 keys on a 6 × 17 matrix. Columns `GP0`–`GP16`, rows 0–5 on `GP22`, `GP21`,
`GP20`, `GP19`, `GP18`, `GP17`, `COL2ROW`.

**Rev 0.1–0.3 boards need the old row order** (`GP17`–`GP22`). Don't flash this
build onto them. Their last matching firmware source is commit `a04f761`.

The firmware has run on a rev 0.3 board. The rev 0.4 pin map has not run on
hardware yet.

Make example for this keyboard (after setting up your build environment):

    make alps75_zug:default

Flashing example for this keyboard:

    make alps75_zug:default:flash

See the [build environment setup](https://docs.qmk.fm/#/getting_started_build_tools)
and the [make instructions](https://docs.qmk.fm/#/getting_started_make_guide) for
more information. Brand new to QMK? Start with our
[Complete Newbs Guide](https://docs.qmk.fm/#/newbs).

## Bootloader

The case has no BOOTSEL hole, so there are three ways into the RP2040 bootloader,
in descending order of convenience:

* **Fn + Esc** — `QK_BOOT` on layer 1. `Fn` is the 1u key to the right of the
  right Option.
* **Hold Esc while plugging in** — Bootmagic. Works even if the keymap is broken.
  It also clears the saved VIA settings, so export them first.
* **The physical BOOTSEL button** — on the back of the PCB, reachable with the
  bottom case off. It is not reachable through the plate.

Keep at least one of the first two in any keymap you flash.
