"""Geometry factories for the alps75-zug top-mount case.

Frame (shared by every part, so the assembly needs no transforms):
  X/Y = the plate frame of plate-88keys.jscad (origin at the Esc switch centre,
        +X right, +Y towards the back), Z = 0 at the PCB TOP surface, +Z up.

Mounting (top mount, sandwich style): the plate is clamped between the top
frame's bosses (above) and the bottom case's bosses (below) at its 10 M3 holes.
M3x12 socket-head screws go up from underneath through the bottom case and the
plate into M3 threads tapped straight into the top frame's bosses (the case is
machined from aluminium, so it needs no inserts). The two shells meet below the
plate (SPLIT_Z): the plate sits in a pocket of the top frame, hidden behind its
wall, and the bottom case's bosses rise above their rim to reach it. Tightening
the screws closes the seam and clamps the 1.2 mm plate at the same time. The PCB
hangs from the plate by its soldered switches and touches nothing else.

Top shape: the AEK's F-row and number-row keycaps sit 2-7 mm higher than the rest
(their skirts are cut at an angle, back higher). So the top frame is flat at the
front and beside R2-R5, ramps up beside R1 and R0 to just under the F-row skirts,
and stays flat from there to the back wall, where "zug" is engraved. Underneath,
every hidden face is flat, so the frame machines from two sides with no 3D surfacing
inside: the pocket ceiling is 2.5 mm under the top at the front and stays there under
the ramp (whose sides are solid), then steps up to 2.5 mm under the back plateau,
behind a 2.5 mm lip along the key opening's back edge.
"""
from __future__ import annotations

import math
import sys

from cadgen import build123d as bd
from cadgen import srgb

from lib import refs

# ---- Vertical stack (Z) -------------------------------------------------------
PCB_TOP_Z = 0.0
PCB_BOTTOM_Z = PCB_TOP_Z - refs.PCB_THICKNESS            # -1.6
PLATE_BOTTOM_Z = 3.3                                      # Alps: plate top 4.5 above PCB, 1.2 plate
PLATE_TOP_Z = PLATE_BOTTOM_Z + refs.PLATE_THICKNESS       # 4.5
SEAM_BELOW_PLATE = 1.8    # top frame wall runs this far past the plate's underside, so no seam gap shows the plate
SPLIT_Z = PLATE_BOTTOM_Z - SEAM_BELOW_PLATE               # 1.5, seam between top frame and bottom case

# PCB underside to floor. The tallest things under the PCB are the Alps switch pins (~1.7-2 mm
# through a 1.6 mm board, plus the solder cone) and the SOD-123F diodes (~1.1 mm): 3.0 mm leaves
# ~1 mm over untrimmed pins, so they need no trimming.
AIR_BELOW_PCB = 3.0
FLOOR_T = 2.5             # machined aluminium: 2.5 mm walls, panel and floor are plenty stiff
FLOOR_TOP_Z = PCB_BOTTOM_Z - AIR_BELOW_PCB                # -4.6
CASE_BOTTOM_Z = FLOOR_TOP_Z - FLOOR_T                     # -7.1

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
TOP_PANEL_T = 2.5         # the panel keeps this thickness under the ramp and the back plateau too
CASE_TOP_Z = PLATE_TOP_Z + FRAME_ABOVE_PLATE              # 12.5
PANEL_BOTTOM_Z = CASE_TOP_Z - TOP_PANEL_T                 # 10.0 (5.5 mm air gap above the plate)

# ---- Plan view (XY) -------------------------------------------------------------
WALL_T = 2.5
PLATE_GAP = 0.3           # plate edge to inner wall, each side (the plate is laser-cut to +-0.1, the case machined)
PCX, PCY, PW, PD, PR = refs.PLATE_OUTLINE
INNER_W, INNER_D, INNER_R = PW + 2 * PLATE_GAP, PD + 2 * PLATE_GAP, PR + PLATE_GAP
OUTER_W, OUTER_D, OUTER_R = INNER_W + 2 * WALL_T, INNER_D + 2 * WALL_T, INNER_R + WALL_T
INNER_X0, INNER_X1 = PCX - INNER_W / 2, PCX + INNER_W / 2
INNER_Y0, INNER_Y1 = PCY - INNER_D / 2, PCY + INNER_D / 2
OUTER_X0, OUTER_Y0 = PCX - OUTER_W / 2, PCY - OUTER_D / 2

U = 19.05                 # key pitch
KEY_OPENING_MARGIN = 1.0  # key-area edge to frame opening (keycaps are ~0.45 mm inside the key area)
KEY_OPENING_R = 2.0       # inside corners for a Ø4 end mill; the corner keycaps still clear them by 1.2 mm

# ---- Sloped top (side profile, in Y) -----------------------------------------------
# Flat at CASE_TOP_Z up to the R2/R1 boundary, a straight ramp beside R1 and R0 up to the back
# edge of the F-row keys, then a plateau at PLATEAU_Z to the back wall. The plateau sits
# PLATEAU_GAP under the back edge of the F-row skirts.
RAMP_ROWS = 2             # the ramp runs beside the last RAMP_ROWS rows (R1 and R0)
PLATEAU_GAP = 0.8
PLATEAU_ABOVE_PLATE = AEK_ROWS[0][0] - PLATEAU_GAP       # 14.5
PLATEAU_Z = PLATE_TOP_Z + PLATEAU_ABOVE_PLATE             # 19.0
RAMP_BEND_R = 20.0        # rounds the two bends of the profile (~1.7 mm either side of each)
# The hollow under the plateau: a flat pocket TOP_PANEL_T under its top, starting PLATEAU_LIP behind
# the key opening. The lip that leaves along the opening's back edge reaches down to PANEL_BOTTOM_Z,
# and the pocket's front edge lies past the ramp's upper bend, so the panel is TOP_PANEL_T thick there.
PLATEAU_LIP = 2.5
PLATEAU_POCKET_Z = PLATEAU_Z - TOP_PANEL_T                # 16.5

# ---- Fasteners --------------------------------------------------------------------
# M3 x 12 socket-head cap screws (ISO 4762) go up from counterbores in the bottom case, through its
# bosses and the plate, into M3 x 0.5 threads tapped straight into the top frame's bosses.
M3_CLEAR_D = 3.4
M3_HEAD_CBORE_D = 6.5     # ISO 4762 M3 head is 5.5 mm
TOP_BOSS_D = 8.0
# Tapped holes, modelled as the tap-drill hole; the thread itself is a drawing callout (ORDERING.md,
# "Machining notes"). They start at the boss face, which is the plate top (z 4.5). The front bosses
# are the tight ones: the top surface above them is CASE_TOP_Z (12.5), 8 mm up, and every hole has
# the same depth.
TAP_DRILL_D = 2.5
THREAD_DEPTH = 5.0        # full thread, z 4.5-9.5 (1.67 x D)
TAP_DRILL_DEPTH = 5.7     # to the full diameter, z 10.2: 0.7 mm (1.4 pitches) of runout for a bottoming tap or a thread mill
TAP_DRILL_POINT = 118.0   # standard twist-drill point angle, degrees
TAP_DRILL_TIP = (TAP_DRILL_D / 2) / math.tan(math.radians(TAP_DRILL_POINT / 2))   # the point's cone, 0.75 mm
TAP_MIN_METAL = 1.5       # metal left between the drill's tip and the top surface (front bosses: 1.55)
SCREW_L = 12.0            # M3 x 12, length under the head
SCREW_ENGAGEMENT = 4.5    # screw length inside the thread (1.5 x D)
BOTTOM_BOSS_UPPER_D = 6.0 # must stay 0.5 mm clear of the PCB edge (holes sit 3.5 mm outside it)
BOTTOM_BOSS_LOWER_D = 10.0
BOTTOM_BOSS_STEP_Z = PCB_BOTTOM_Z - 0.5                   # -2.1: wide section stays 0.5 mm under the PCB bottom
# Screw head seat, placed for SCREW_ENGAGEMENT: the M3 x 12 then ends at z 9.0, 0.5 mm short of the end
# of the full thread (9.5) and 1.2 mm short of the drill's full-diameter bottom (10.2). The counterbore
# is wider than the upper boss, so a ring of its ceiling lies right under the boss's step: 0.9 mm of
# aluminium (BOTTOM_BOSS_STEP_Z - CBORE_TOP_Z), which carries no load (the head bears inside Ø5.5).
CBORE_TOP_Z = PLATE_TOP_Z + SCREW_ENGAGEMENT - SCREW_L    # -3.0
assert PLATE_TOP_Z + TAP_DRILL_DEPTH + TAP_DRILL_TIP <= CASE_TOP_Z - TAP_MIN_METAL, "tap drill breaks through the front bezel"
assert CBORE_TOP_Z + SCREW_L <= PLATE_TOP_Z + THREAD_DEPTH - 0.5, "screw runs past the full thread"
assert BOTTOM_BOSS_STEP_Z - CBORE_TOP_Z >= 0.5, "counterbore ceiling too thin under the boss step"

# ---- Machining ------------------------------------------------------------------------
# The shells' hidden insides are pockets cut from the seam face, each a flat-ceilinged prism. A boss
# near a wall is merged into it as a lug (the boss plus a boss-wide strip out to the wall), so no
# slot narrower than a cutter is left between them, and every inside vertical corner of a pocket gets
# the radius an end mill leaves.
LUG_REACH = 6.0           # a hole closer than this to an inner wall (all 10 are 4.3 mm away) merges its boss into it
POCKET_CORNER_R = 3.0     # inside vertical corners of the pockets: a Ø6 end mill, which reaches 15 mm deep comfortably

# ---- Openings -----------------------------------------------------------------------
# Micro-USB plug overmold ~11 x 7 mm centred ~2.3 mm above the PCB top (Pico 1 mm + receptacle).
# The 13 x 9 mm opening spans the seam, so each shell carries its part as a notch in the left wall,
# open at the seam face: a cutter reaches it from the seam side, in the same setup as the shell's
# pocket. Its corners are square in the wall's plane (YZ); in plan it runs straight through the wall.
USB_CENTER_Z = 2.3
USB_CUT_W, USB_CUT_H = 13.0, 9.0
USB_Z0, USB_Z1 = USB_CENTER_Z - USB_CUT_H / 2, USB_CENTER_Z + USB_CUT_H / 2   # -2.2, 6.8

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
ENGRAVE_DEPTH = 0.4       # milled; reads clearly once bead-blasted and anodized, and leaves 2.1 mm of panel
# Where a glyph wraps round a sharp spike of panel (the inside corners of z, u and g), the spike
# would taper to a knife edge that burrs; rounding those corners ends it in a 1 mm wide round.
ENGRAVE_NOTCH_R = 0.5
# The glyphs are pockets cut with a Ø0.6 end mill, so their own corners get its radius. (A Ø1
# doesn't fit: the g's ear and tail leave too little straight edge beside their corners for R0.5.)
ENGRAVE_CUTTER_R = 0.3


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


def _rect(x0, y0, x1, y1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2) * bd.Rectangle(x1 - x0, y1 - y0)


def _inner():
    """Plan of the inside of the walls."""
    return bd.Pos(PCX, PCY) * bd.RectangleRounded(INNER_W, INNER_D, INNER_R)


def _lug(x, y, d):
    """Plan of a Ø d boss at (x, y) merged into every inner wall closer than LUG_REACH: the circle plus a
    strip as wide as the boss out past each such wall and, at a corner, the square between the two."""
    r = d / 2
    xa = INNER_X0 - 1 if x - INNER_X0 < LUG_REACH else x
    xb = INNER_X1 + 1 if INNER_X1 - x < LUG_REACH else x
    ya = INNER_Y0 - 1 if y - INNER_Y0 < LUG_REACH else y
    yb = INNER_Y1 + 1 if INNER_Y1 - y < LUG_REACH else y
    parts = [bd.Pos(x, y) * bd.Circle(r)]
    if xa < xb:
        parts.append(_rect(xa, y - r, xb, y + r))
    if ya < yb:
        parts.append(_rect(x - r, ya, x + r, yb))
    if xa < xb and ya < yb:
        parts.append(_rect(xa, ya, xb, yb))
    return parts[0].fuse(*parts[1:]) if len(parts) > 1 else parts[0]


def _wrap(face, v, n=72):
    """Share of a small circle round vertex v that lies inside the flat `face`: 0.25 at a square corner,
    0.5 where the outline runs straight or smooth through v, 0.75 at a square notch."""
    ring = [bd.Vector(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) * 0.02 for k in range(n)]
    return sum(face.is_inside(bd.Vector(v) + d) for d in ring) / n


def _pocket(region, lugs, z0, z1):
    """A pocket between heights z0 and z1: the plan `region` less the boss `lugs`, with every corner an end
    mill can't cut square (those the pocket wraps less than half way round) rounded to POCKET_CORNER_R."""
    faces = (region - lugs).faces()
    assert len(faces) == 1, f"pocket plan split into {len(faces)} faces"
    face = faces[0]
    face = face.fillet_2d(POCKET_CORNER_R, [v for v in face.vertices() if _wrap(face, v) < 0.45])
    return bd.Pos(0, 0, z0) * bd.extrude(face, amount=z1 - z0)


def _tap_drill(x, y):
    """Tap-drill hole for an M3 thread, from the boss face up: Ø TAP_DRILL_D x TAP_DRILL_DEPTH plus the drill
    point. The point ends in a Ø0.1 flat at the apex's height: a true apex tessellates with open edges."""
    z1 = PLATE_TOP_Z + TAP_DRILL_DEPTH
    point = bd.Pos(x, y, z1) * bd.Cone(TAP_DRILL_D / 2, 0.05, TAP_DRILL_TIP,
                                       align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return _cyl(x, y, TAP_DRILL_D, PLATE_TOP_Z - 1, z1) + point


def _usb_notch(z0, z1):
    """The part of the USB opening between heights z0 and z1: a slot through the left wall for the Pico's plug."""
    ny = refs.PICO_USB_NOTCH[1]
    return _box(OUTER_X0 - 1, ny - USB_CUT_W / 2, INNER_X0 + 1, ny + USB_CUT_W / 2, z0, z1)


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


def _plateau_pocket():
    """Plan of the pocket under the back plateau: the inside of the walls behind the lip."""
    y0 = key_area()[3] + KEY_OPENING_MARGIN + PLATEAU_LIP
    ra, rb = _ramp_ys()
    bend = RAMP_BEND_R * math.tan(math.atan((PLATEAU_Z - CASE_TOP_Z) / (rb - ra)) / 2)   # half the bend's run
    assert y0 >= rb + bend, "the plateau pocket reaches under the ramp's upper bend"
    return _inner() & _rect(INNER_X0 - 1, y0, INNER_X1 + 1, INNER_Y1 + 1)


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


def make_top_frame():
    top = PLATEAU_Z + 1
    frame = _slab(OUTER_W, OUTER_D, OUTER_R, SPLIT_Z, top) & _under_top(0)
    # Hollow under the panel, cut from the seam face in flat-ceilinged levels: the plate's pocket, then
    # round the boss lugs up to the front panel (also under the ramp), then up under the plateau.
    frame -= _slab(INNER_W, INNER_D, INNER_R, SPLIT_Z - 1, PLATE_TOP_Z)
    lugs = [_lug(x, y, TOP_BOSS_D) for x, y, _ in refs.PLATE_HOLES]
    frame -= _pocket(_inner(), lugs, SPLIT_Z - 1, PANEL_BOTTOM_Z)
    frame -= _pocket(_plateau_pocket(), lugs, SPLIT_Z - 1, PLATEAU_POCKET_Z)

    kx0, ky0, kx1, ky1 = key_area()
    m = KEY_OPENING_MARGIN
    opening = _slab(kx1 - kx0 + 2 * m, ky1 - ky0 + 2 * m, KEY_OPENING_R, PANEL_BOTTOM_Z - 1, top + 1,
                    cx=(kx0 + kx1) / 2, cy=(ky0 + ky1) / 2)
    frame -= opening

    frame -= [_tap_drill(x, y) for x, y, _ in refs.PLATE_HOLES]

    frame -= _usb_notch(SPLIT_Z - 1, USB_Z1)   # open at the seam

    frame = _fillet_edges(frame, _top_edges(frame)[0], TOP_EDGE_FILLET)
    # the engraving is cut after the fillets
    frame = _fillet_edges(frame, _top_edges(frame)[1], KEY_OPENING_FILLET)
    frame -= _engraving()
    frame.label = "top_frame"
    return frame


def _engraving():
    """Text cutter: ink scaled to ENGRAVE_SPAN_KEYS key widths, right-aligned to the keys."""
    kx0, ky0, kx1, ky1 = key_area()
    ref = bd.Text(ENGRAVE_TEXT, font_size=10, font_path=ENGRAVE_FONT, align=None)
    size = 10 * ENGRAVE_SPAN_KEYS * U / ref.bounding_box().size.X
    text = bd.Text(ENGRAVE_TEXT, font_size=size, font_path=ENGRAVE_FONT, align=None)
    text = bd.Sketch([_round_glyph(f) for f in text.faces()])
    bb = text.bounding_box()
    cy = ky1 + ENGRAVE_FRACTION * ((OUTER_Y0 + OUTER_D) - ky1)
    text = bd.Pos(kx1 - bb.max.X, cy - (bb.min.Y + bb.max.Y) / 2, top_z_at(cy) - ENGRAVE_DEPTH) * text   # on the plateau
    return bd.extrude(text, amount=ENGRAVE_DEPTH + 1)


def _round_glyph(face):
    """Round a glyph's corners: those that leave a spike of panel under 90° (the glyph wraps more than
    270° round them) to ENGRAVE_NOTCH_R, then those the cutter can't cut sharp (the glyph wraps less
    than half way round them) to ENGRAVE_CUTTER_R."""
    face = face.fillet_2d(ENGRAVE_NOTCH_R, [v for v in face.vertices() if _wrap(face, v) > 0.75])
    return face.fillet_2d(ENGRAVE_CUTTER_R, [v for v in face.vertices() if _wrap(face, v) < 0.45])


def make_bottom_case():
    case = _slab(OUTER_W, OUTER_D, OUTER_R, CASE_BOTTOM_Z, SPLIT_Z)
    # Cut from the seam face in two levels: down to the bosses' step round the narrow upper lugs, then
    # down to the floor round the wide lower ones.
    upper = [_lug(x, y, BOTTOM_BOSS_UPPER_D) for x, y, _ in refs.PLATE_HOLES]
    lower = [_lug(x, y, BOTTOM_BOSS_LOWER_D) for x, y, _ in refs.PLATE_HOLES]
    case -= _pocket(_inner(), upper, BOTTOM_BOSS_STEP_Z, SPLIT_Z + 1)
    case -= _pocket(_inner(), lower, FLOOR_TOP_Z, SPLIT_Z + 1)
    # above the rim the bosses stand free up to the plate: there the top frame's wall comes down past them
    case += [_cyl(x, y, BOTTOM_BOSS_UPPER_D, SPLIT_Z - 0.5, PLATE_BOTTOM_Z) for x, y, _ in refs.PLATE_HOLES]
    case -= [_cyl(x, y, M3_CLEAR_D, CASE_BOTTOM_Z - 1, PLATE_BOTTOM_Z + 1) for x, y, _ in refs.PLATE_HOLES]
    case -= [_cyl(x, y, M3_HEAD_CBORE_D, CASE_BOTTOM_Z - 1, CBORE_TOP_Z) for x, y, _ in refs.PLATE_HOLES]
    case -= _usb_notch(USB_Z0, SPLIT_Z + 1)    # open at the seam

    outer_bottom = _face_at(case, CASE_BOTTOM_Z).outer_wire().edges()
    case = _fillet_edges(case, outer_bottom, BOTTOM_EDGE_FILLET)
    case.label = "bottom_case"
    return case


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
    for cx, cy, w, d, r in (refs.PICO_USB_NOTCH, refs.PICO_BOOTSEL):
        cuts.append(_slab(w, d, r, PLATE_BOTTOM_Z - 1, PLATE_TOP_Z + 1, cx=cx, cy=cy))
    plate -= cuts
    plate.label = "plate"
    return plate


def make_pcb():
    board = bd.extrude(bd.Polygon(*refs.PCB_OUTLINE, align=None), amount=refs.PCB_THICKNESS, dir=(0, 0, 1))
    board = bd.Pos(0, 0, PCB_BOTTOM_Z) * board
    board.label = "pcb"
    px, py = refs.PICO_CENTER
    pico = _box(px - 25.5, py - 10.5, px + 25.5, py + 10.5, PCB_TOP_Z, PCB_TOP_Z + 1.0)
    # micro-USB receptacle: overhangs the Pico's -X edge by ~1.3 mm, top ~3.7 mm above the PCB
    usb = _box(px - 25.5 - 1.3, py - 3.75, px - 25.5 + 4.1, py + 3.75, PCB_TOP_Z + 1.0, PCB_TOP_Z + 3.7)
    pico = pico + usb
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
