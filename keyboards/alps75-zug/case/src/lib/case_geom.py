"""Geometry factories for the alps75-zug top-mount case.

Frame (shared by every part, so the assembly needs no transforms):
  X/Y = the plate frame of plate-88keys.jscad (origin at the Esc switch centre,
        +X right, +Y towards the back), Z = 0 at the PCB TOP surface, +Z up.

Mounting (top mount, sandwich style): the plate is clamped between the top
frame's bosses (above) and the bottom case's bosses (below) at its 10 M3 holes.
M3x10 socket-head screws go up from underneath through the bottom case and the
plate into M3 heat-set inserts in the top frame. The two shells meet below the
plate (SPLIT_Z): the plate sits in a pocket of the top frame, hidden behind its
wall, and the bottom case's bosses rise above their rim to reach it. Tightening
the screws closes the seam and clamps the 1.2 mm plate at the same time. The PCB
hangs from the plate by its soldered switches and touches nothing else.

Top shape: the AEK's F-row and number-row keycaps sit 2-7 mm higher than the rest
(their skirts are cut at an angle, back higher). So the top frame is flat at the
front and beside R2-R5, ramps up beside R1 and R0 to just under the F-row skirts,
and stays flat from there to the back wall, where "zug" is engraved. The 3 mm top
panel follows that profile, so the raised part is hollow.

Against print warping: arched ribs under the back plateau, tied together at their front
ends by a wall behind the F-row (one rounded sound opening per bay), and a rounded inside corner
all round where the panel meets the walls in the top frame; in the bottom case, a rounded inside
corner all round where the floor meets the walls and a criss-cross of 2 mm floor ribs (the floor
sits 2 mm lower to keep 4 mm of air between them and the PCB).

The Pico is soldered to the back of the PCB, USB towards the left wall. The floor has no ribs under it,
and the USB opening is in the bottom case only, below the seam.
"""
from __future__ import annotations

import math
import sys

from cadgen import build123d as bd
from cadgen import srgb

from lib import refs

# JLC3DP's upload check warns about any wall under 0.8 mm. Where a feature below could leave a thin
# sliver (the counterbore shelf, the engraving), it is held to this.
MIN_WALL = 1.0

# ---- Vertical stack (Z) -------------------------------------------------------
PCB_TOP_Z = 0.0
PCB_BOTTOM_Z = PCB_TOP_Z - refs.PCB_THICKNESS            # -1.6
PLATE_BOTTOM_Z = 3.3                                      # Alps: plate top 4.5 above PCB, 1.2 plate
PLATE_TOP_Z = PLATE_BOTTOM_Z + refs.PLATE_THICKNESS       # 4.5
SEAM_BELOW_PLATE = 1.8    # top frame wall runs this far past the plate's underside, so no seam gap shows the plate
SPLIT_Z = PLATE_BOTTOM_Z - SEAM_BELOW_PLATE               # 1.5, seam between top frame and bottom case

# PCB underside to the top of the floor ribs. Away from the Pico, the tallest things under the PCB are the
# Alps switch pins (~1.7-2 mm through a 1.6 mm board, plus the solder cone) and the SOD-123F diodes
# (~1.1 mm), so untrimmed pins keep ~2 mm. The Pico's USB receptacle hangs 4.2 mm under the PCB: there
# are no ribs below it (PICO_POCKET_*), and 4.0 leaves 1.8 mm between it and the floor. With 3.0 that would be
# 0.8 mm, which the print's, the PCB's and the Pico's tolerances could use up together, and the case
# would then press on the USB port. The air is kept above the ribs, so the floor sits FLOOR_RIB_H lower.
AIR_BELOW_PCB = 4.0
FLOOR_T = 3.0
FLOOR_RIB_H = 2.0         # criss-cross stiffening ribs on the floor (see "Stiffening ribs" below)
FLOOR_RIB_T = 2.0
FLOOR_TOP_Z = PCB_BOTTOM_Z - AIR_BELOW_PCB - FLOOR_RIB_H  # -7.6
CASE_BOTTOM_Z = FLOOR_TOP_Z - FLOOR_T                     # -10.6

# ---- Raspberry Pi Pico (U1) on the back of the PCB --------------------------------
# A USB-C clone with the official Pico's 51 x 21 mm footprint, soldered flush to the PCB. The receptacle
# sits on the Pico's outer face and overhangs its USB end. Its height and overhang were read off photos (+-0.3 mm).
PICO_L, PICO_W, PICO_T = 51.0, 21.0, 1.0
PICO_USB_H = 3.2          # receptacle, above the Pico's outer face
PICO_USB_W = 8.94         # standard USB-C receptacle
PICO_USB_L = 7.3          # its length, typical; only the reference model uses it
PICO_USB_OVERHANG = 1.5
PICO_USB_MOUTH_X = refs.PICO_CENTER[0] - PICO_L / 2 - PICO_USB_OVERHANG   # -13.08
PICO_BOTTOM_Z = PCB_BOTTOM_Z - PICO_T - PICO_USB_H        # -5.8, the receptacle's outer face
# The two M2 x 5 screws at the end away from the USB port, heads on the plate side, nylon nuts on the Pico.
PICO_HOLES = ((37.42, 28.55), (37.42, 17.15))
PICO_SCREW_CLEAR_D = 2.2  # holes in the PCB
PICO_SCREW_L = 5.0        # from the PCB top: the tip ends at -5.0
PICO_SCREW_HEAD_D, PICO_SCREW_HEAD_H = 3.8, 2.0           # at most; the plate is 3.3 mm above the PCB
PICO_NUT_AF, PICO_NUT_H = 4.0, 1.6
# No floor ribs within this much of PICO_CENTER (half sizes, X and Y): the Pico plus 3 and 2 mm. On the left the
# pocket runs on to the wall, so no stubs of rib are left between it and the USB opening.
PICO_POCKET_X, PICO_POCKET_Y = 28.5, 12.5
assert PICO_BOTTOM_Z - FLOOR_TOP_Z >= 1.5, "the Pico's USB receptacle is too close to the floor"

# ---- AEK keycaps (measured) -----------------------------------------------------
# Heights above the plate TOP, read off side photos of the caps on the real plate (2026-11-21;
# no calipers, so +-0.5 mm). Scale checked four ways in the same photo: the plate edge (1.2 mm),
# a cap's bottom (18.2 mm), the row pitch (19.05 mm) and the printed frame wall (8.2 mm).
# R0 and R1 skirts are cut at an angle (back higher); the F-row caps rock a little on their
# stems, so R0's front edge reads 12.3-13.5 depending on the photo.
# Per layout row (0 = F-row at the back ... 5 = space-bar row at the front):
#   (skirt bottom at the back edge, at the front edge, top rim at the back edge, at the front edge)
AEK_ROWS = {
    0: (15.3, 12.3, 21.9, 21.5),
    1: (10.7, 8.3, 18.3, 18.0),
    2: (8.9, 8.3, 17.1, 17.3),
    3: (8.4, 8.4, 15.3, 16.1),
    4: (8.4, 8.4, 14.4, 15.9),
    5: (8.4, 8.4, 14.5, 17.7),
}

FRAME_ABOVE_PLATE = 8.0   # top surface at the front and beside R2-R5: 0.4 mm under their skirts (8.4)
TOP_PANEL_T = 3.0         # the panel keeps this thickness under the ramp and the back plateau too
CASE_TOP_Z = PLATE_TOP_Z + FRAME_ABOVE_PLATE              # 12.5
PANEL_BOTTOM_Z = CASE_TOP_Z - TOP_PANEL_T                 # 9.5 (5 mm air gap above the plate)

# ---- Plan view (XY) -------------------------------------------------------------
WALL_T = 3.0
# Plate edge to inner wall, each side. JLC3DP quotes +-0.4 % on long FDM parts: up to +-0.69 mm per side
# over the 345 mm inner width, so the plate still drops in at the worst of it. The walls don't locate the
# plate, the screws do, and this gap does nothing for them (see M3_CLEAR_D).
PLATE_GAP = 1.0
PCX, PCY, PW, PD, PR = refs.PLATE_OUTLINE
INNER_W, INNER_D, INNER_R = PW + 2 * PLATE_GAP, PD + 2 * PLATE_GAP, PR + PLATE_GAP
OUTER_W, OUTER_D, OUTER_R = INNER_W + 2 * WALL_T, INNER_D + 2 * WALL_T, INNER_R + WALL_T
INNER_X0, INNER_X1 = PCX - INNER_W / 2, PCX + INNER_W / 2
INNER_Y0, INNER_Y1 = PCY - INNER_D / 2, PCY + INNER_D / 2
OUTER_X0, OUTER_Y0 = PCX - OUTER_W / 2, PCY - OUTER_D / 2

U = 19.05                 # key pitch
KEY_OPENING_MARGIN = 1.0  # key-area edge to frame opening (keycaps are ~0.45 mm inside the key area)
KEY_OPENING_R = 1.0

# ---- Sloped top (side profile, in Y) -----------------------------------------------
# Flat at CASE_TOP_Z up to the R2/R1 boundary, a straight ramp beside R1 and R0 up to the back
# edge of the F-row keys, then a plateau at PLATEAU_Z to the back wall. The plateau sits
# PLATEAU_GAP under the back edge of the F-row skirts.
RAMP_ROWS = 2             # the ramp runs beside the last RAMP_ROWS rows (R1 and R0)
PLATEAU_GAP = 0.8
PLATEAU_ABOVE_PLATE = AEK_ROWS[0][0] - PLATEAU_GAP       # 14.5
PLATEAU_Z = PLATE_TOP_Z + PLATEAU_ABOVE_PLATE             # 19.0
RAMP_BEND_R = 20.0        # rounds the two bends of the profile (~1.7 mm either side of each)

# ---- Fasteners --------------------------------------------------------------------
# The inserts in the top frame set where the screws are. The bottom case's holes take the mismatch between
# the two prints; 3.6 is the most the upper boss allows (BOTTOM_BOSS_UPPER_D): it leaves 1.2 mm of wall,
# JLC3DP's FDM minimum. The plate's 3.8 holes are fixed: if the frame prints more than ~0.24 % off, the end
# inserts have to be set where the plate's holes are (case/src/README.md, "If the holes don't line up").
M3_CLEAR_D = 3.6
M3_HEAD_CBORE_D = 6.5     # ISO 4762 M3 head is 5.5 mm
INSERT_HOLE_D = 4.0       # McMaster 94459A769 M3 heat-set insert, 3.4 mm installed length: max hole 4.0
INSERT_HOLE_DEPTH = 5.0   # from the plate top; the insert fills z 4.5-7.9, the rest takes the displaced melt
TOP_BOSS_D = 8.0
BOTTOM_BOSS_UPPER_D = 6.0 # must stay 0.5 mm clear of the PCB edge (holes sit 3.5 mm outside it)
BOTTOM_BOSS_LOWER_D = 11.0 # must run into the wall: where it only touches it, the kernel loses the whole tray
BOTTOM_BOSS_STEP_Z = PCB_BOTTOM_Z - 0.5                   # -2.1: wide section stays 0.5 mm under the PCB bottom
# Screw head seat. The counterbore is wider than the upper boss, so a ring of its ceiling lies right
# under the boss's step: that ring is only BOTTOM_BOSS_STEP_Z - CBORE_TOP_Z thick. That's why the seat
# has to stay under the PCB, and why the step sits as close under the PCB as it can.
# M3x10 (McMaster 91292A113) from here ends at z=6.9: 2.4 mm into the 3.4 mm insert (z 4.5-7.9),
# 2.6 mm short of the hole bottom (z 9.5).
CBORE_TOP_Z = BOTTOM_BOSS_STEP_Z - MIN_WALL               # -3.1
RIB_REACH = 6.0           # a hole closer than this to an inner wall gets a rib to that wall

# ---- Stiffening ribs ---------------------------------------------------------------------
# JLC3DP's review flagged both shells as at high risk of warping (long, flat, frame-like). These
# ribs stiffen the spots the screws can't pull flat; they don't make the warning go away.
# Top frame: arched ribs under the back plateau, front to back, PLATEAU_RIBS_PER_SPAN between each
# pair of neighbouring back bosses. They hang from the panel, stay PLATEAU_RIB_GAP above the plate,
# and end PLATEAU_RIB_SETBACK behind the key opening so they don't show through it.
PLATEAU_RIBS_PER_SPAN = 2
PLATEAU_RIB_T = 2.0
PLATEAU_RIB_GAP = 1.0           # > JLC3DP's FDM tolerance (+-0.3 mm), so a rib never lands on the plate
PLATEAU_RIB_SETBACK = 1.0
PLATEAU_RIB_FOOT = 4.0          # flat length at each end of the arch
PLATEAU_RIB_CROWN = 3.0         # rib depth left under the panel at the top of the arch
# A wall behind the F-row ties the ribs' front ends together, wall to wall: it stiffens the plateau's
# free front edge (74 mm between ribs around the middle bosses) and turns the back rail from an L into
# a channel with the ribs as bulkheads. It is as thick as the ribs, flush with their front ends, and
# runs from PLATEAU_RIB_GAP above the plate up into the panel. Each bay between two ribs (or a rib and
# a side wall) has one rounded opening, so sound from the cavity under the plateau still reaches the
# key area; the bands above and below it and the posts beside the ribs keep the wall a frame.
SOUND_PORT_TOP = 4.0            # wall left under the panel above each opening
SOUND_PORT_BOTTOM = 2.0         # wall left above its free bottom edge, below each opening
SOUND_PORT_POST = 3.0           # wall left beside each rib (or side wall), from its face
SOUND_PORT_R = 2.0              # corner radius of the openings (<= half their height)
# Bottom case: a criss-cross of flat ribs (FLOOR_RIB_T x FLOOR_RIB_H) on the floor, two families at
# +-45 deg, FLOOR_RIB_PITCH apart (measured square to the ribs), wall to wall, symmetric about the
# case centre. Diagonal ribs resist twist, which ribs along X or Y barely do: in a voxel FE of the tray,
# +2 mm of wall height alone gave twist x1.39 / bow x1.57 over the old tray, and this lattice on top
# x1.49 / x1.64, with the floor's middle x1.20 stiffer. That FE predates the rib-free pocket under the Pico
# (PICO_POCKET_*) and the 1 mm deeper tray; it was not redone for them.
FLOOR_RIB_PITCH = 38.0   # leaves every rib either well into a boss or >= 5.5 mm clear of it (no slivers)
FLOOR_RIB_ANGLE = 45.0
# There are no tall ribs on the inside of the bottom case's back wall: a voxel FE (2026-12-16) found
# that 5 floor-to-rim ribs there changed twist and bow by < 1 % and warp proxies by < 6 %; they only
# braced the back wall against leaning (x1.1-1.2), which nothing loads in use.
# Sacrificial tie bars (top frame, cut off before assembly): one beam per plateau rib, across the key
# opening from the front wall to the wall behind the F-row, so the long open frame holds its shape while
# it prints and cools. Each end is a thin tab into the wall, above the plate and out of sight: under
# the front lip, and at the F-row wall's foot in front of a rib. The gap at each end leaves room for
# flush cutters; the stubs left over clear the plate by PLATEAU_RIB_GAP.
# On by default, for the print file (export_stl.py) only: assembly.py and case-proto
# show the finished frame, so they ask for tie_bars=False.
TIE_BARS = True
TIE_BAR_T = 2.0                 # beam thickness (X)
TIE_BAR_TOP_GAP = 1.0           # beam top below the front lip's underside
TIE_BAR_END_GAP = 3.0           # beam end to the wall face it is tabbed to (cutter access)
TIE_BAR_TAB_W = 1.2             # tab width (X); JLC3DP's minimum FDM wall
TIE_BAR_TAB_H = 2.0             # tab height (Z), from PLATEAU_RIB_GAP above the plate up
# Cross-stitch between the tie bars: TIE_LATTICE_ROWS X-braces stacked front to back in every bay, and in
# the two end bays out to the side walls, tabbed to them the same way under the side lips. The braces run
# between node rows that start TIE_LATTICE_MARGIN inside the key opening, front and back. With 2 rows the
# side nodes miss the bosses on the side walls; check that again before changing either number.
TIE_LATTICE_ROWS = 2            # 0 = tie bars only
TIE_LATTICE_MARGIN = 5.0
RIB_ROOT_R = 1.0          # concave fillet where every rib meets the panel, floor or a wall
# Concave fillets in the shells' inside corners, all the way round. Each wall and the panel or floor
# it meets form an open L section along every rail; the fillet stiffens it. Neither can stop partway:
# the corner runs on round the case without a break (the wall's rounded corners and the ramp's bends
# are tangent), and the kernel carries a fillet along such a chain. In the case's four corners the
# screw bosses and their ribs already fill the corner, so a vertical gusset there would add nothing.
PANEL_INNER_FILLET = 2.5  # top frame: panel underside to wall (front, sides up the ramp, back)
FLOOR_INNER_FILLET = 2.5  # bottom case: floor top to wall; up the wall to -5.1, 3.5 mm under the PCB (8 mm in from it)

# ---- Openings -----------------------------------------------------------------------
# USB-C plug body at most 12 x 7 mm, centred on the receptacle, 4.2 mm below the PCB top. The opening is in the
# bottom case only: it ends 1.95 mm under the seam. Its lower edge is 0.35 mm below the floor's top surface,
# and so is the plug's (0.1 mm), so the cut runs on into the floor until past the receptacle's mouth.
USB_CENTER_Z = PCB_BOTTOM_Z - PICO_T - PICO_USB_H / 2     # -4.2
USB_CUT_W, USB_CUT_H, USB_CUT_R = 13.0, 7.5, 0.5          # z -7.95 to -0.45; a larger radius would touch a square-cornered plug
USB_CUT_X1 = refs.PICO_CENTER[0] - 25.0                   # -11.08, 2 mm past the receptacle's mouth
assert USB_CENTER_Z - USB_CUT_H / 2 - CASE_BOTTOM_Z >= 2.5, "too little of the case left below the USB opening"

# ---- Finishing ------------------------------------------------------------------------
TOP_EDGE_FILLET = 2.5
BOTTOM_EDGE_FILLET = 1.5
KEY_OPENING_FILLET = 0.8

# ---- Engraving -----------------------------------------------------------------------
# "zug" in Arial Black on the back bezel. The ink spans the last two key columns, ending flush
# with the right edge of the keys, and its bounding box is centred one third of the way from
# the back edge of the F-row keys to the back edge of the case.
ENGRAVE_TEXT = "zug"
ENGRAVE_FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"   # macOS system font (not redistributable)
ENGRAVE_SPAN_KEYS = 2
ENGRAVE_FRACTION = 1 / 3   # 0 = back edge of the keys, 1 = back edge of the case
ENGRAVE_DEPTH = 1.0   # JLC3DP's minimum engraved detail: 0.8 mm resin/nylon, 1.0 mm FDM
# Where a glyph wraps round a sharp spike of panel (the inside corners of z, u and g), the spike
# tapers to a knife edge. Rounding those corners ends each spike in a MIN_WALL-wide round.
ENGRAVE_NOTCH_R = MIN_WALL / 2


def key_area():
    """(x0, y0, x1, y1) of the keycap grid, from the plate's switch list."""
    xs0 = [x - w * U / 2 for x, y, rot, w in refs.SWITCHES]
    xs1 = [x + w * U / 2 for x, y, rot, w in refs.SWITCHES]
    ys = [y for x, y, rot, w in refs.SWITCHES]
    return min(xs0), min(ys) - U / 2, max(xs1), max(ys) + U / 2


def _slab(w, d, r, z0, z1, cx=PCX, cy=PCY):
    return bd.Pos(cx, cy, z0) * bd.extrude(bd.RectangleRounded(w, d, r), amount=z1 - z0)


def _cyl(x, y, d, z0, z1):
    return bd.Pos(x, y, z0) * bd.Cylinder(d / 2, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def _box(x0, y0, x1, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )


def _ribs(x, y, width, z0, z1):
    """Webs from a boss at (x, y) to every inner wall closer than RIB_REACH (overlapping 1 mm into it)."""
    h = width / 2
    out = []
    if x - INNER_X0 < RIB_REACH:
        out.append(_box(INNER_X0 - 1, y - h, x, y + h, z0, z1))
    if INNER_X1 - x < RIB_REACH:
        out.append(_box(x, y - h, INNER_X1 + 1, y + h, z0, z1))
    if y - INNER_Y0 < RIB_REACH:
        out.append(_box(x - h, INNER_Y0 - 1, x + h, y, z0, z1))
    if INNER_Y1 - y < RIB_REACH:
        out.append(_box(x - h, y, x + h, INNER_Y1 + 1, z0, z1))
    return out


def _usb_cut():
    """The opening for the Pico's USB plug, from outside the left wall to USB_CUT_X1, through the wall and the
    top of the floor behind it."""
    profile = bd.Plane.YZ * bd.Pos(refs.PICO_CENTER[1], USB_CENTER_Z) * bd.RectangleRounded(USB_CUT_W, USB_CUT_H, USB_CUT_R)
    x0 = OUTER_X0 - 1
    return bd.Pos(x0, 0, 0) * bd.extrude(profile, amount=USB_CUT_X1 - x0)


def _face_at(part, z):
    """The single planar face lying at height z (top or bottom face of a shell)."""
    faces = [f for f in part.faces().filter_by(bd.Plane.XY) if abs(f.center().Z - z) < 1e-6]
    return max(faces, key=lambda f: f.area)


def _fillet_edges(part, edges, radius):
    try:
        return bd.fillet(edges, radius)
    except Exception as exc:  # keep the part valid if the kernel refuses a fillet, but say so
        print(f"warning: {radius} mm fillet on {len(edges)} edges failed ({exc}); left sharp", file=sys.stderr)
        return part


def _ramp_ys():
    """(y0, y1): the ramp starts at the R2/R1 boundary and ends at the back edge of the F-row keys."""
    ky1 = key_area()[3]
    return ky1 - RAMP_ROWS * U, ky1


def top_z_at(y):
    """Height of the top surface at plan position y (straight segments; the bend rounding moves it < 0.1 mm)."""
    y0, y1 = _ramp_ys()
    if y <= y0:
        return CASE_TOP_Z
    if y >= y1:
        return PLATEAU_Z
    return CASE_TOP_Z + (PLATEAU_Z - CASE_TOP_Z) * (y - y0) / (y1 - y0)


def _under_top(drop):
    """Everything below the top surface lowered by `drop`: the side profile extruded across the case in X."""
    y0, y1 = _ramp_ys()
    ya, yb, z_low = OUTER_Y0 - 1, OUTER_Y0 + OUTER_D + 1, SPLIT_Z - 2
    zb, zp = CASE_TOP_Z - drop, PLATEAU_Z - drop
    profile = bd.Polygon((ya, z_low), (yb, z_low), (yb, zp), (y1, zp), (y0, zb), (ya, zb), align=None)
    bends = [v for v in profile.vertices()
             if any(abs(v.X - py) < 1e-6 and abs(v.Y - pz) < 1e-6 for py, pz in ((y0, zb), (y1, zp)))]
    profile = bd.fillet(bends, RAMP_BEND_R)
    # Plane.YZ maps the profile's (x, y) to (Y, Z)
    return bd.Pos(OUTER_X0 - 1, 0, 0) * bd.extrude(bd.Plane.YZ * profile, amount=OUTER_W + 2, dir=(1, 0, 0))


def _top_edges(part):
    """Edges where the top surface meets a wall, split into (outer edges, key-opening edges)."""
    faces = [f for f in part.faces() if f.center().Z > PANEL_BOTTOM_Z + 0.1 and f.normal_at().Z > 0.3]
    seen = {}
    for f in faces:
        for e in f.edges():
            seen[e] = seen.get(e, 0) + 1   # an edge shared by two top faces is a bend, not a boundary
    kx0, ky0, kx1, ky1 = key_area()
    m = KEY_OPENING_MARGIN + 0.5
    outer, opening = [], []
    for e, n in seen.items():
        if n == 1:
            p = e.position_at(0.5)
            inside = kx0 - m < p.X < kx1 + m and ky0 - m < p.Y < ky1 + m
            (opening if inside else outer).append(e)
    return outer, opening


def _between(values, n):
    """n evenly spaced positions inside every gap between neighbouring sorted values."""
    v = sorted(set(round(a, 3) for a in values))
    return [a + (b - a) * (k + 1) / (n + 1) for a, b in zip(v, v[1:]) for k in range(n)]


def _root_fillets(t, r, origin, x_dir, z_dir, length, overlap=0.5):
    """Concave fillets of radius r on both sides of a rib of thickness t, as one strip.
    The profile lies in Plane(origin, x_dir, z_dir): u across the rib, v away from the face the rib
    stands on (v < 0 is inside that face). It is extruded `length` along z_dir."""
    w = t / 2 + r
    prof = bd.Pos(0, (r - overlap) / 2) * bd.Rectangle(2 * w, r + overlap)
    prof -= [bd.Pos(sx * w, r) * bd.Circle(r) for sx in (-1, 1)]
    return bd.extrude(bd.Plane(origin=origin, x_dir=x_dir, z_dir=z_dir) * prof, amount=length)


def _plateau_rib_xs():
    y_back = max(y for _, y, _ in refs.PLATE_HOLES)
    return _between([x for x, y, _ in refs.PLATE_HOLES if abs(y - y_back) < 1e-6], PLATEAU_RIBS_PER_SPAN)


def _plateau_ribs():
    """Arched ribs (in YZ) under the back plateau, between the back bosses."""
    xs = _plateau_rib_xs()
    y0 = key_area()[3] + KEY_OPENING_MARGIN + PLATEAU_RIB_SETBACK
    y1 = INNER_Y1 + 1                                            # 1 mm into the back wall
    z0 = PLATE_TOP_Z + PLATEAU_RIB_GAP
    z1 = PLATEAU_Z - TOP_PANEL_T + 0.5                           # 0.5 mm into the panel
    a = (INNER_Y1 - y0) / 2 - PLATEAU_RIB_FOOT                   # arch half-span
    b = (PLATEAU_Z - TOP_PANEL_T - PLATEAU_RIB_CROWN) - z0       # arch rise
    ym = (y0 + INNER_Y1) / 2
    profile = bd.Rectangle(y1 - y0, z1 - z0, align=(bd.Align.MIN, bd.Align.MIN)) \
        - bd.Pos(ym - y0, 0) * bd.Ellipse(a, b)
    profile = bd.Pos(y0, z0) * profile
    rib = bd.extrude(bd.Plane.YZ * profile, amount=PLATEAU_RIB_T / 2, both=True)
    panel_z = PLATEAU_Z - TOP_PANEL_T
    out = []
    for x in xs:
        out.append(bd.Pos(x, 0, 0) * rib)
        # roots: along the panel underside (v = -Z), and down the back wall (v = -Y)
        out.append(_root_fillets(PLATEAU_RIB_T, RIB_ROOT_R, (x, y0, panel_z), (1, 0, 0), (0, 1, 0), INNER_Y1 - y0))
        out.append(_root_fillets(PLATEAU_RIB_T, RIB_ROOT_R, (x, INNER_Y1, z0), (-1, 0, 0), (0, 0, 1), panel_z - z0))
    return out


def _plateau_wall():
    """The wall behind the F-row that ties the plateau ribs' front ends together, with root fillets
    along the panel and up the ribs and side walls, minus one rounded sound opening per bay."""
    t, r = PLATEAU_RIB_T, RIB_ROOT_R
    y0 = key_area()[3] + KEY_OPENING_MARGIN + PLATEAU_RIB_SETBACK         # flush with the ribs' front ends
    yc = y0 + t / 2
    z0 = PLATE_TOP_Z + PLATEAU_RIB_GAP
    panel_z = PLATEAU_Z - TOP_PANEL_T
    wall = _box(INNER_X0 - 1, y0, INNER_X1 + 1, y0 + t, z0, panel_z + 0.5)
    # roots along the panel underside (v = -Z)
    wall += _root_fillets(t, r, (INNER_X1, yc, panel_z), (0, 1, 0), (-1, 0, 0), INNER_W)
    # vertical roots where the wall meets each face it ends on or crosses: the ribs' sides, the side walls
    # (the ribs only run behind the wall, so their roots are kept on that side)
    xs = _plateau_rib_xs()
    behind = _box(INNER_X0 - 1, yc, INNER_X1 + 1, y0 + t + r + 1, z0 - 1, panel_z + 1)
    faces = [(INNER_X0, 1, False), (INNER_X1, -1, False)] + \
        [(x + sx * PLATEAU_RIB_T / 2, sx, True) for x in xs for sx in (-1, 1)]
    for fx, nx, rib in faces:     # nx: the face's outward normal in X (+1 faces +X)
        # Plane(x_dir=+Y, z_dir) puts v along z_dir x x_dir, so the strip runs down for +X, up for -X
        root = _root_fillets(t, r, (fx, yc, panel_z if nx > 0 else z0), (0, 1, 0), (0, 0, -nx), panel_z - z0)
        wall += root & behind if rib else root
    # one opening per bay
    edges = [INNER_X0] + [x for x in xs for _ in (0, 1)] + [INNER_X1]
    bays = [(edges[i] + (PLATEAU_RIB_T / 2 if i else 0), edges[i + 1] - (PLATEAU_RIB_T / 2 if i + 2 < len(edges) else 0))
            for i in range(0, len(edges), 2)]
    pz0, pz1 = z0 + SOUND_PORT_BOTTOM, panel_z - SOUND_PORT_TOP
    for a, b in bays:
        w = b - a - 2 * SOUND_PORT_POST
        port = bd.Plane.XZ * bd.Pos((a + b) / 2, (pz0 + pz1) / 2) * bd.RectangleRounded(w, pz1 - pz0, SOUND_PORT_R)
        wall -= bd.Pos(0, y0 - 1, 0) * bd.extrude(port, amount=-(t + 2))
    return wall


def _tie_bars(tab_w=TIE_BAR_TAB_W, tab_h=TIE_BAR_TAB_H, end_gap=TIE_BAR_END_GAP, rows=TIE_LATTICE_ROWS):
    """Sacrificial beams across the key opening, one per plateau rib, tabbed to the front wall and to the
    F-row wall. The beam runs from the frame's bottom (SPLIT_Z) to TIE_BAR_TOP_GAP under the front lip.
    `rows` X-braces per bay tie the beams to each other and to the side walls, so once the tabs are cut
    the whole lattice drops out of the frame's open bottom in one piece."""
    t = TIE_BAR_T
    y_front = INNER_Y0                                                    # front wall's inner face
    y_back = key_area()[3] + KEY_OPENING_MARGIN + PLATEAU_RIB_SETBACK     # F-row wall's front face
    z0, z1 = SPLIT_Z, PANEL_BOTTOM_Z - TIE_BAR_TOP_GAP
    tz0 = PLATE_TOP_Z + PLATEAU_RIB_GAP                                   # tabs: above the plate, below the lip's
    tz1 = tz0 + tab_h                                                     # corner fillet (it starts 2.5 under the lip)
    out = []
    for x in _plateau_rib_xs():
        out.append(_box(x - t / 2, y_front + end_gap, x + t / 2, y_back - end_gap, z0, z1))
        out.append(_box(x - tab_w / 2, y_front - 0.5, x + tab_w / 2, y_front + end_gap + 0.5, tz0, tz1))
        out.append(_box(x - tab_w / 2, y_back - end_gap - 0.5, x + tab_w / 2, y_back + 0.5, tz0, tz1))
    if not rows:
        return out

    ky0, ky1 = key_area()[1] - KEY_OPENING_MARGIN, key_area()[3] + KEY_OPENING_MARGIN     # the opening
    ya, yb = ky0 + TIE_LATTICE_MARGIN, ky1 - TIE_LATTICE_MARGIN
    ys = [ya + (yb - ya) * k / rows for k in range(rows + 1)]
    xl, xr = INNER_X0 + end_gap + t / 2, INNER_X1 - end_gap - t / 2                       # nodes at the side walls
    for y in ys:
        out += [_cyl(x, y, t, z0, z1) for x in (xl, xr)]
        out.append(_box(INNER_X0 - 0.5, y - tab_w / 2, xl, y + tab_w / 2, tz0, tz1))
        out.append(_box(xr, y - tab_w / 2, INNER_X1 + 0.5, y + tab_w / 2, tz0, tz1))
    xs = [xl, *_plateau_rib_xs(), xr]
    for xa, xb in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            for p, q in (((xa, y0), (xb, y1)), ((xa, y1), (xb, y0))):
                out.append(_brace(p, q, t, z0, z1))
    return out


def _brace(p, q, t, z0, z1):
    """An upright web of thickness t from plan point p to q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    box = bd.Box(math.hypot(dx, dy), t, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return bd.Pos((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z0) * bd.Rot(0, 0, math.degrees(math.atan2(dy, dx))) * box


def make_top_frame(tie_bars=None):
    """The top frame as printed, with the sacrificial tie bars; tie_bars=False gives the finished frame.
    The default is TIE_BARS."""
    tie_bars = TIE_BARS if tie_bars is None else tie_bars
    top = PLATEAU_Z + 1
    frame = _slab(OUTER_W, OUTER_D, OUTER_R, SPLIT_Z, top) & _under_top(0)
    frame -= _slab(INNER_W, INNER_D, INNER_R, SPLIT_Z - 1, top) & _under_top(TOP_PANEL_T)   # hollow under the panel

    kx0, ky0, kx1, ky1 = key_area()
    m = KEY_OPENING_MARGIN
    opening = _slab(kx1 - kx0 + 2 * m, ky1 - ky0 + 2 * m, KEY_OPENING_R, PANEL_BOTTOM_Z - 1, top + 1,
                    cx=(kx0 + kx1) / 2, cy=(ky0 + ky1) / 2)
    frame -= opening
    # before the bosses and ribs, which would break the corner into pieces; they merge over it
    frame = bd.fillet(_panel_wall_edges(frame), PANEL_INNER_FILLET)

    bosses = []
    for x, y, _ in refs.PLATE_HOLES:
        # up into the panel at the boss's highest point (the panel rises towards the back)
        z1 = top_z_at(y + TOP_BOSS_D / 2) - TOP_PANEL_T + 0.5
        bosses.append(_cyl(x, y, TOP_BOSS_D, PLATE_TOP_Z, z1))
        bosses += _ribs(x, y, TOP_BOSS_D, PLATE_TOP_Z, z1)
    frame += bosses
    frame += _plateau_ribs()
    frame += _plateau_wall()
    if tie_bars:
        frame += _tie_bars()
    frame -= [_cyl(x, y, INSERT_HOLE_D, PLATE_TOP_Z - 1, PLATE_TOP_Z + INSERT_HOLE_DEPTH) for x, y, _ in refs.PLATE_HOLES]

    frame = _fillet_edges(frame, _top_edges(frame)[0], TOP_EDGE_FILLET)
    # the engraving is cut after the fillets
    frame = _fillet_edges(frame, _top_edges(frame)[1], KEY_OPENING_FILLET)
    frame -= _engraving()
    frame.label = "top_frame"
    return frame


def _inner_wall_dist(x, y):
    """Signed plan distance from (x, y) to the inner wall's rounded rectangle (> 0 outside)."""
    hx, hy = INNER_W / 2 - INNER_R, INNER_D / 2 - INNER_R
    qx, qy = abs(x - PCX) - hx, abs(y - PCY) - hy
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - INNER_R


def _panel_wall_edges(frame):
    """The concave edges where the panel's underside meets the inner wall, all the way round."""
    edges = [e for e in frame.edges()
             if e.center().Z > PANEL_BOTTOM_Z - 0.1
             and all(abs(_inner_wall_dist(p.X, p.Y)) < 1e-4 for p in (e.position_at(t) for t in (0, 0.5, 1)))]
    assert edges, "no panel-to-wall edges found"
    return edges


def _engraving():
    """Text cutter: ink scaled to ENGRAVE_SPAN_KEYS key widths, right-aligned to the keys."""
    kx0, ky0, kx1, ky1 = key_area()
    ref = bd.Text(ENGRAVE_TEXT, font_size=10, font_path=ENGRAVE_FONT, align=None)
    size = 10 * ENGRAVE_SPAN_KEYS * U / ref.bounding_box().size.X
    text = bd.Text(ENGRAVE_TEXT, font_size=size, font_path=ENGRAVE_FONT, align=None)
    text = bd.Sketch([_round_notches(f, ENGRAVE_NOTCH_R) for f in text.faces()])
    bb = text.bounding_box()
    cy = ky1 + ENGRAVE_FRACTION * ((OUTER_Y0 + OUTER_D) - ky1)
    text = bd.Pos(kx1 - bb.max.X, cy - (bb.min.Y + bb.max.Y) / 2, top_z_at(cy) - ENGRAVE_DEPTH) * text   # on the plateau
    return bd.extrude(text, amount=ENGRAVE_DEPTH + 1)


def _round_notches(face, radius):
    """Fillet the corners where a flat face wraps more than 270° round the point, i.e. leaves a
    spike of less than 90° outside it."""
    n = 72
    ring = [bd.Vector(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) * 0.02 for k in range(n)]
    notches = [v for v in face.vertices() if sum(face.is_inside(bd.Vector(v) + d) for d in ring) > 0.75 * n]
    return face.fillet_2d(radius, notches)


def make_bottom_case():
    assert BOTTOM_BOSS_LOWER_D / 2 > HOLE_TO_WALL + 0.1, "the lower bosses only touch the wall, or miss it"
    case = _slab(OUTER_W, OUTER_D, OUTER_R, CASE_BOTTOM_Z, SPLIT_Z)
    case -= _slab(INNER_W, INNER_D, INNER_R, FLOOR_TOP_Z, SPLIT_Z + 1)
    # before the bosses and ribs, which would break the corner into pieces; they merge over it
    case = bd.fillet(_face_at(case, FLOOR_TOP_Z).outer_wire().edges(), FLOOR_INNER_FILLET)

    bosses = []
    for x, y, _ in refs.PLATE_HOLES:
        bosses.append(_cyl(x, y, BOTTOM_BOSS_LOWER_D, FLOOR_TOP_Z - 0.5, BOTTOM_BOSS_STEP_Z))
        bosses.append(_cyl(x, y, BOTTOM_BOSS_UPPER_D, BOTTOM_BOSS_STEP_Z - 0.5, PLATE_BOTTOM_Z))
        # ribs stop at the seam: above it the top frame's wall comes down past the boss
        bosses += _ribs(x, y, BOTTOM_BOSS_UPPER_D, FLOOR_TOP_Z - 0.5, SPLIT_Z)
    case += bosses
    case += _floor_lattice()
    case -= [_cyl(x, y, M3_CLEAR_D, CASE_BOTTOM_Z - 1, PLATE_BOTTOM_Z + 1) for x, y, _ in refs.PLATE_HOLES]
    case -= [_cyl(x, y, M3_HEAD_CBORE_D, CASE_BOTTOM_Z - 1, CBORE_TOP_Z) for x, y, _ in refs.PLATE_HOLES]
    case -= _usb_cut()


    outer_bottom = _face_at(case, CASE_BOTTOM_Z).outer_wire().edges()
    case = _fillet_edges(case, outer_bottom, BOTTOM_EDGE_FILLET)
    case.label = "bottom_case"
    return case


def _floor_lattice():
    """Criss-cross floor ribs with root fillets, clipped to the cavity (and 1 mm into the walls), with a
    rib-free pocket under the Pico."""
    t, r, hgt = FLOOR_RIB_T, RIB_ROOT_R, FLOOR_RIB_H
    w = t / 2 + r
    prof = bd.Pos(0, (hgt - 0.5) / 2) * bd.Rectangle(t, hgt + 0.5)                 # the rib, 0.5 into the floor
    prof += bd.Pos(0, (r - 0.5) / 2) * bd.Rectangle(2 * w, r + 0.5) - [bd.Pos(sx * w, r) * bd.Circle(r) for sx in (-1, 1)]
    half = math.hypot(INNER_W, INNER_D) / 2 + 5                                     # long enough to cross the cavity
    n = int(half // FLOOR_RIB_PITCH) + 1
    ribs = []
    for sign in (1, -1):
        a = math.radians(FLOOR_RIB_ANGLE) * sign
        dx, dy = math.cos(a), math.sin(a)                                           # along the rib
        for k in range(-n, n + 1):
            ox, oy = PCX - dy * k * FLOOR_RIB_PITCH, PCY + dx * k * FLOOR_RIB_PITCH  # offset square to the rib
            gap = _rib_in_pico_pocket(ox, oy, dx, dy, w)                            # ends cut square to the rib
            spans = [(-half, half)]
            if gap:                                                                 # drop a scrap left against a wall
                spans = [s for s, t in (((-half, gap[0]), gap[0]), ((gap[1], half), gap[1]))
                         if _inner_wall_dist(ox + dx * t, oy + dy * t) < -2 * w]
            for t0, t1 in spans:
                plane = bd.Plane(origin=(ox + dx * t0, oy + dy * t0, FLOOR_TOP_Z), x_dir=(-dy, dx, 0), z_dir=(dx, dy, 0))
                ribs.append(bd.extrude(plane * prof, amount=t1 - t0))
    clip = _slab(INNER_W + 2, INNER_D + 2, INNER_R + 1, FLOOR_TOP_Z - 1, FLOOR_TOP_Z + hgt + 1)
    return (ribs[0] + ribs[1:]) & clip


def _rib_in_pico_pocket(ox, oy, dx, dy, w):
    """(t0, t1): the stretch, along (dx, dy) from (ox, oy), where a rib of half width w runs over the Pico's
    rib-free pocket; None if it misses it. Clipping the ribs with the pocket's box instead would leave a
    45 deg knife edge at every rib end."""
    px, py = refs.PICO_CENTER
    x0, x1, y0, y1 = INNER_X0 - 2, px + PICO_POCKET_X, py - PICO_POCKET_Y, py + PICO_POCKET_Y
    # the pocket's corners as (distance along the rib, distance to its side)
    c = [((x - ox) * dx + (y - oy) * dy, (y - oy) * dx - (x - ox) * dy) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    ts = [t for t, u in c if abs(u) <= w]
    for (ta, ua), (tb, ub) in zip(c, c[1:] + c[:1]):
        ts += [ta + (tb - ta) * (side - ua) / (ub - ua) for side in (-w, w) if (ua - side) * (ub - side) < 0]
    return (min(ts), max(ts)) if ts else None


# ---- Insert practice coupon ------------------------------------------------------------
# Two copies of the top frame's edge, face to face, under one panel: 4 copies of its insert boss, with
# the same wall, rib and hole, the same distance from the wall and the same Z, so it prints in the top
# frame's orientation (rim down) and the iron meets the same 3 mm recess below the rim. Its size is the
# smallest part JLC3DP takes in PA12-CF, exactly; the panel is thicker than the frame's to make up the
# height. Printed with the case to practise pressing inserts in. It sits at the origin and is not part
# of the assembly.
COUPON_SIZE = 30.0        # square in plan
COUPON_H = 15.0           # from the rim (SPLIT_Z) up; the panel takes whatever the frame's edge doesn't
COUPON_PITCH = 15.0       # bosses along each wall
COUPON_PER_WALL = 2
HOLE_TO_WALL = min(x - INNER_X0 for x, _, _ in refs.PLATE_HOLES)   # 5.0, as in the case
assert COUPON_PITCH * COUPON_PER_WALL <= COUPON_SIZE, "the coupon's bosses run past its open ends"
assert COUPON_SIZE / 2 - WALL_T - HOLE_TO_WALL > TOP_BOSS_D / 2 + MIN_WALL, "the coupon's facing bosses meet"
assert SPLIT_Z + COUPON_H >= CASE_TOP_Z, "the coupon's panel is thinner than the top frame's"


def make_insert_coupon():
    y0, y1 = WALL_T, COUPON_SIZE - WALL_T                    # inner faces of the two walls
    coupon = _box(0, 0, COUPON_SIZE, COUPON_SIZE, SPLIT_Z, SPLIT_Z + COUPON_H)
    coupon -= _box(-1, y0, COUPON_SIZE + 1, y1, SPLIT_Z - 1, PANEL_BOTTOM_Z)

    x_mid = (COUPON_PER_WALL - 1) / 2
    xs = [COUPON_SIZE / 2 + (i - x_mid) * COUPON_PITCH for i in range(COUPON_PER_WALL)]
    h, z1 = TOP_BOSS_D / 2, PANEL_BOTTOM_Z + 0.5
    for x in xs:
        # (hole centre, rib from there to 1 mm inside the wall)
        for y, rib in ((y0 + HOLE_TO_WALL, (y0 - 1, y0 + HOLE_TO_WALL)), (y1 - HOLE_TO_WALL, (y1 - HOLE_TO_WALL, y1 + 1))):
            coupon += _cyl(x, y, TOP_BOSS_D, PLATE_TOP_Z, z1)
            coupon += _box(x - h, rib[0], x + h, rib[1], PLATE_TOP_Z, z1)
            coupon -= _cyl(x, y, INSERT_HOLE_D, PLATE_TOP_Z - 1, PLATE_TOP_Z + INSERT_HOLE_DEPTH)
    coupon.label = "insert_coupon"
    return coupon


# ---- Reference parts (not manufactured here; for fit checks and snapshots) ------------

def make_plate():
    plate = _slab(PW, PD, PR, PLATE_BOTTOM_Z, PLATE_TOP_Z)
    sx, sy = refs.SWITCH_CUTOUT
    cuts = []
    for x, y, rot, _ in refs.SWITCHES:
        w, d = (sy, sx) if rot else (sx, sy)
        cuts.append(_slab(w, d, 0.5, PLATE_BOTTOM_Z - 1, PLATE_TOP_Z + 1, cx=x, cy=y))
    tw, td = refs.STAB_CUTOUT
    cuts += [_slab(tw, td, 0.5, PLATE_BOTTOM_Z - 1, PLATE_TOP_Z + 1, cx=x, cy=y) for x, y in refs.STABS]
    cuts += [_cyl(x, y, 2 * r, PLATE_BOTTOM_Z - 1, PLATE_TOP_Z + 1) for x, y, r in refs.PLATE_HOLES]
    plate -= cuts
    plate.label = "plate"
    return plate


def make_pcb():
    board = bd.extrude(bd.Polygon(*refs.PCB_OUTLINE, align=None), amount=refs.PCB_THICKNESS, dir=(0, 0, 1))
    board = bd.Pos(0, 0, PCB_BOTTOM_Z) * board
    board -= [_cyl(x, y, PICO_SCREW_CLEAR_D, PCB_BOTTOM_Z - 1, PCB_TOP_Z + 1) for x, y in PICO_HOLES]
    board.label = "pcb"
    px, py = refs.PICO_CENTER
    face_z = PCB_BOTTOM_Z - PICO_T                                                  # the Pico's outer face
    pico = _box(px - PICO_L / 2, py - PICO_W / 2, px + PICO_L / 2, py + PICO_W / 2, face_z, PCB_BOTTOM_Z)
    pico += _box(PICO_USB_MOUTH_X, py - PICO_USB_W / 2, PICO_USB_MOUTH_X + PICO_USB_L, py + PICO_USB_W / 2,
                 PICO_BOTTOM_Z, face_z)
    for x, y in PICO_HOLES:
        pico += _cyl(x, y, 2.0, PCB_TOP_Z - PICO_SCREW_L, PCB_TOP_Z)
        pico += _cyl(x, y, PICO_SCREW_HEAD_D, PCB_TOP_Z, PCB_TOP_Z + PICO_SCREW_HEAD_H)
        nut = bd.extrude(bd.RegularPolygon(PICO_NUT_AF / 2, 6, major_radius=False), amount=PICO_NUT_H)
        pico += bd.Pos(x, y, face_z - PICO_NUT_H) * nut
    pico.label = "pico"
    return bd.Compound(children=[board, pico], label="pcb_assembly")


KEYCAP_GAP = 0.9          # 19.05 pitch minus ~18.15 keycap footprint
# Row heights and tilts come from AEK_ROWS (measured, at the top of this file).
KEYCAP_TOP_INSET_X = 5.5  # skirt-to-top taper, total across the width
KEYCAP_TOP_DEPTH = 14.0   # top surface depth (front to back), every row (photos: 13.4-15.6)
KEYCAP_DISH_DEPTH = 0.8   # cylindrical dish sag across the width (1u-2u keys)
KEYCAP_DISH_DEPTH_WIDE = 0.5   # 2.25u-2.75u keys; the space bar (>= 6u) is left flat
AEK_ALPHA = "#D9D3C5"     # platinum alphas
AEK_MOD = "#A9A396"       # darker modifiers / F-row / nav column


def _tilted_plane(x, y, back, front, depth):
    """Plane through heights `back`/`front` (above the plate top) at y +- depth/2; tilted about X."""
    tilt = math.degrees(math.atan2(back - front, depth))   # + = back higher
    return bd.Plane(origin=(x, y, PLATE_TOP_Z + (back + front) / 2), x_dir=(1, 0, 0), z_dir=(0, 0, 1)).rotated((tilt, 0, 0))


def _keycap(x, y, w, row):
    skirt_back, skirt_front, top_back, top_front = AEK_ROWS[row]
    bw, bdp = w * U - KEYCAP_GAP, U - KEYCAP_GAP
    tw, tdp = bw - KEYCAP_TOP_INSET_X, KEYCAP_TOP_DEPTH
    bottom_plane = _tilted_plane(x, y, skirt_back, skirt_front, bdp)
    top_plane = _tilted_plane(x, y, top_back, top_front, tdp)
    cap = bd.loft([bottom_plane * bd.Rectangle(bw, bdp), top_plane * bd.Rectangle(tw, tdp)])
    depth = 0.0 if w >= 6 else (KEYCAP_DISH_DEPTH if w <= 2 else KEYCAP_DISH_DEPTH_WIDE)
    if depth:
        radius = tw ** 2 / (8 * depth) + depth / 2      # cylinder through the top's side edges
        dish = top_plane * bd.Pos(0, 0, radius - depth) * bd.Rot(90, 0, 0) * bd.Cylinder(radius, tdp + 10)
        cap = cap - dish
    return cap


def make_keycaps():
    """AEK-profile keycaps from the photo measurements, one labelled solid per key (visual/clearance reference)."""
    caps = []
    for i, (x, y, rot, w) in enumerate(refs.SWITCHES):
        row = round(-y / U)
        cap = _keycap(x, y, w, row)
        cap.label = f"keycap_r{row}_{i}"
        is_mod = row == 0 or w > 1.0 or x > 280
        cap.color = srgb(AEK_MOD if is_mod else AEK_ALPHA)
        caps.append(cap)
    return bd.Compound(children=caps, label="keycaps")
