"""2D drawing for the top frame's CNC order: the 10 tapped M3 holes and the notes JLCCNC reads only from a drawing.

JLCCNC takes the geometry from case_top.step, but threads, tolerances and finish masking "are strictly based on
the 2D drawing" (their ordering guidelines). The STEP models each tapped hole as its Ø2.5 tap drill; this sheet
calls out the thread. Upload it with the STEP, under the same name, and tick "Threads: YES" on the order page.

One A3 sheet: a plan view (1:2) locating H1-H10 from the part's outer faces, a section through one hole (5:1),
the hole table, notes and a title block. Every number comes from lib/case_geom.py and lib/refs.py.

The sheet is written as SVG and printed to PDF by headless Google Chrome (no extra Python packages needed):
    ~/.venvs/cadgen/bin/python src/case_top_drawing.py      # from case/ -> PDF/case_top.pdf
"""
from __future__ import annotations

import math
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from lib import refs  # noqa: E402
from lib.case_geom import (  # noqa: E402
    CASE_TOP_Z, INNER_D, INNER_R, INNER_W, KEY_OPENING_MARGIN, KEY_OPENING_R, OUTER_D, OUTER_R, OUTER_W,
    OUTER_X0, OUTER_Y0, PLATE_TOP_Z, PLATEAU_Z, SCREW_ENGAGEMENT, SPLIT_Z, TAP_DRILL_D, TAP_DRILL_DEPTH,
    TAP_DRILL_POINT, TAP_DRILL_TIP, THREAD_DEPTH, TOP_BOSS_D, WALL_T, key_area, top_z_at,
)

OUT = pathlib.Path(__file__).resolve().parent.parent / "PDF" / "case_top.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
REVISION = "v0.3"
DRAWING_DATE = "2026-12-16"

THREAD = "M3×0.5-6H"
THREAD_MAJOR_D = 3.0
PITCH = 0.5

SHEET_W, SHEET_H = 420.0, 297.0      # A3 landscape, mm
MARGIN = 10.0
PLAN_SCALE = 0.5                      # 1:2
DETAIL_SCALE = 5.0                    # 5:1
LINE, THIN = 0.5, 0.25
FONT = "Helvetica, Arial, sans-serif"


# ---- Holes, numbered front row left to right, then the middle row, then the back row ----------------
def holes():
    """[(label, x, y, metal_over_point)] in the case frame."""
    pts = sorted(((x, y) for x, y, _ in refs.PLATE_HOLES), key=lambda p: (round(p[1], 3), p[0]))
    point_z = PLATE_TOP_Z + TAP_DRILL_DEPTH + TAP_DRILL_TIP
    return [(f"H{i + 1}", x, y, top_z_at(y) - point_z) for i, (x, y) in enumerate(pts)]


HOLES = holes()
THIN_HOLES = [h for h in HOLES if h[3] < 2.0]


def _ranges(labels):
    """'H1–H6' for a consecutive run, else the labels joined with commas."""
    nums = [int(s[1:]) for s in labels]
    if nums == list(range(nums[0], nums[-1] + 1)):
        return f"H{nums[0]}–H{nums[-1]}"
    return ", ".join(labels)


THIN_LABELS = _ranges([h[0] for h in THIN_HOLES])
MIN_METAL = min(h[3] for h in HOLES)
RUNOUT = TAP_DRILL_DEPTH - THREAD_DEPTH


# ---- SVG helpers ---------------------------------------------------------------------------------------
def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def line(x0, y0, x1, y1, w=LINE, dash=None, color="#000"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{f(x0)}" y1="{f(y0)}" x2="{f(x1)}" y2="{f(y1)}" stroke="{color}" stroke-width="{w}"{d}/>'


def rect(x, y, w, h, r=0.0, sw=LINE, fill="none", dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}" ry="{f(r)}" '
            f'fill="{fill}" stroke="#000" stroke-width="{sw}"{d}/>')


def circle(cx, cy, r, sw=LINE, dash=None, fill="none"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" stroke="#000" stroke-width="{sw}"{d}/>'


def text(x, y, s, size=3.2, anchor="start", weight="normal", rotate=None):
    rot = f' transform="rotate({rotate} {f(x)} {f(y)})"' if rotate is not None else ""
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{rot}>{s}</text>')


def arrow(x, y, ang, size=2.2):
    """Filled arrowhead with its tip at (x, y), pointing along `ang` (radians, SVG axes)."""
    a, b = ang + math.radians(160), ang - math.radians(160)
    pts = [(x, y), (x + size * math.cos(a), y + size * math.sin(a)), (x + size * math.cos(b), y + size * math.sin(b))]
    return f'<polygon points="{" ".join(f"{f(px)},{f(py)}" for px, py in pts)}" fill="#000"/>'


def hdim(x0, x1, y, label, ext_from=None, size=3.2):
    """Horizontal dimension at height y between x0 and x1; extension lines run down from ext_from (y)."""
    out = [line(x0, y, x1, y, THIN), arrow(x0, y, math.pi), arrow(x1, y, 0)]
    if ext_from is not None:
        s = 1 if ext_from > y else -1
        out += [line(x0, ext_from - s * 1.0, x0, y - s * 1.5, THIN), line(x1, ext_from - s * 1.0, x1, y - s * 1.5, THIN)]
    out.append(text((x0 + x1) / 2, y - 1.0, label, size, "middle"))
    return out


def vdim(x, y0, y1, label, ext_from=None, size=3.2, side=-1, flat=False):
    """Vertical dimension at x between y0 and y1 (paper y); extension lines run from ext_from (x).
    flat: write the label level, beside the dimension line (for a span too short to hold it)."""
    lo, hi = min(y0, y1), max(y0, y1)
    out = [line(x, lo, x, hi, THIN), arrow(x, lo, -math.pi / 2), arrow(x, hi, math.pi / 2)]
    if ext_from is not None:
        s = 1 if ext_from > x else -1
        out += [line(ext_from - s * 0.5, y0, x - s * 1.5, y0, THIN), line(ext_from - s * 0.5, y1, x - s * 1.5, y1, THIN)]
    if flat:
        out.append(text(x + side * 1.5, (lo + hi) / 2 + size * 0.35, label, size, "start" if side > 0 else "end"))
    else:
        # rotated -90, the glyphs hang to the left of their baseline, so the right side needs the text height
        tx = x - 1.2 if side < 0 else x + 1.2 + size * 0.75
        out.append(text(tx, (lo + hi) / 2, label, size, "middle", rotate=-90))
    return out


def leader(x0, y0, x1, y1, label, size=3.2, anchor="start"):
    """Leader from the arrow tip (x0, y0) to (x1, y1), then a short shelf carrying the label."""
    ang = math.atan2(y0 - y1, x0 - x1)
    shelf = 3.0 if anchor == "start" else -3.0
    return [line(x1, y1, x0, y0, THIN), arrow(x0, y0, ang), line(x1, y1, x1 + shelf, y1, THIN),
            text(x1 + shelf + (1.0 if anchor == "start" else -1.0), y1 + 1.1, label, size, anchor)]


# ---- Plan view (top view, as case_top.step lies; the holes open on the underside, so they are hidden) ----
PLAN_X0 = MARGIN + 18.0                         # paper position of datum A (the left outer face)
PLAN_Y_BOTTOM = MARGIN + 22.0 + OUTER_D * PLAN_SCALE   # paper position of datum B (the front outer face)


def px(x):
    return PLAN_X0 + (x - OUTER_X0) * PLAN_SCALE


def py(y):
    return PLAN_Y_BOTTOM - (y - OUTER_Y0) * PLAN_SCALE


def plan_view():
    s = PLAN_SCALE
    out = [text(PLAN_X0, MARGIN + 8.0, "PLAN — VIEW FROM ABOVE (as case_top.step), SCALE 1:2", 4.2, weight="bold"),
           text(PLAN_X0, MARGIN + 13.0, "The 10 holes open on the underside (the seam side), so they are drawn hidden.",
                3.0)]
    x0, y0 = px(OUTER_X0), py(OUTER_Y0 + OUTER_D)
    out.append(rect(x0, y0, OUTER_W * s, OUTER_D * s, OUTER_R * s))
    # plate pocket (hidden, from below) and key opening (through)
    cx, cy = refs.PLATE_OUTLINE[0], refs.PLATE_OUTLINE[1]
    out.append(rect(px(cx - INNER_W / 2), py(cy + INNER_D / 2), INNER_W * s, INNER_D * s, INNER_R * s, THIN, dash="1.5 1"))
    kx0, ky0, kx1, ky1 = key_area()
    m = KEY_OPENING_MARGIN
    out.append(rect(px(kx0 - m), py(ky1 + m), (kx1 - kx0 + 2 * m) * s, (ky1 - ky0 + 2 * m) * s, KEY_OPENING_R * s))
    out.append(text(px((kx0 + kx1) / 2), py((ky0 + ky1) / 2) + 1.2, "KEY OPENING (through)", 3.4, "middle"))
    # USB notch in the left wall (hidden: it is open at the seam face)
    ny = refs.PICO_USB_NOTCH[1]
    out.append(rect(px(OUTER_X0), py(ny + 6.5), WALL_T * s, 13.0 * s, 0, THIN, dash="1 0.7"))
    out += leader(px(OUTER_X0) + 0.6, py(ny), px(OUTER_X0) + 14, py(ny) - 10, "USB notch (left wall)", 2.8)
    # holes
    for label, x, y, _ in HOLES:
        hx, hy = px(x), py(y)
        out.append(circle(hx, hy, TAP_DRILL_D / 2 * s, THIN, dash="0.6 0.4"))
        out.append(circle(hx, hy, TOP_BOSS_D / 2 * s, THIN, dash="0.4 0.6"))
        out.append(line(hx - 3.0, hy, hx + 3.0, hy, 0.18, "3 0.6 0.6 0.6"))
        out.append(line(hx, hy - 3.0, hx, hy + 3.0, 0.18, "3 0.6 0.6 0.6"))
        if y > OUTER_Y0 + OUTER_D - 20:      # back row: above the outline
            out.append(text(hx, py(OUTER_Y0 + OUTER_D) - 2.0, label, 3.4, "middle", "bold"))
        elif y < OUTER_Y0 + 20:              # front row: below it, above the dimension line
            out.append(text(hx, py(OUTER_Y0) + 5.0, label, 3.4, "middle", "bold"))
        else:                                # side holes: inside, towards the middle
            inward = 5.0 if x < refs.PLATE_OUTLINE[0] else -5.0
            out.append(text(hx + inward, hy + 1.2, label, 3.4, "start" if inward > 0 else "end", "bold"))
    # datums and overall dimensions
    bx, by = px(OUTER_X0), py(OUTER_Y0)
    out += hdim(bx, bx + OUTER_W * s, by + 9.0, f"{OUTER_W:.2f}", ext_from=by)
    out += vdim(bx - 9.0, by, by - OUTER_D * s, f"{OUTER_D:.2f}", ext_from=bx)
    out += [rect(bx - 3.0, by + 12.5, 6.0, 5.0, 0, THIN), text(bx, by + 16.3, "A", 3.6, "middle", "bold"),
            line(bx, by + 1.0, bx, by + 12.5, THIN)]
    out += [rect(bx - 17.0, by - 2.5, 5.0, 5.0, 0, THIN), text(bx - 14.5, by + 1.3, "B", 3.6, "middle", "bold"),
            line(bx - 12.0, by, bx - 1.0, by, THIN)]
    out.append(text(bx + OUTER_W * s / 2, by + 17.0, "FRONT", 3.4, "middle", "bold"))
    return out


# ---- Section through one tapped hole, z up on the paper (the hole opens downwards, at the boss face) ------
DET_X = 312.0      # paper x of the hole axis
DET_Y = 86.0       # paper y of the boss face (datum C, z = PLATE_TOP_Z)


def dz(z):
    return DET_Y - (z - PLATE_TOP_Z) * DETAIL_SCALE


def dx(r):
    return DET_X + r * DETAIL_SCALE


def detail():
    k = DETAIL_SCALE
    out = [text(DET_X - 52.0, MARGIN + 8.0, f"DETAIL — SECTION THROUGH {HOLES[0][0]}, SCALE 5:1", 4.2, weight="bold"),
           text(DET_X - 52.0, MARGIN + 13.0, f"Typical of {THIN_LABELS}; H7–H10 are the same hole under the "
                f"plateau ({PLATEAU_Z - PLATE_TOP_Z:.1f} to the top).", 3.0)]
    half = TOP_BOSS_D / 2 + 2.5
    z_top = CASE_TOP_Z
    rd, rm = TAP_DRILL_D / 2, THREAD_MAJOR_D / 2
    z_drill = PLATE_TOP_Z + TAP_DRILL_DEPTH
    z_point = z_drill + TAP_DRILL_TIP
    z_thread = PLATE_TOP_Z + THREAD_DEPTH
    # material, hatched, with the drill hole cut out of it (white)
    out.append(f'<rect x="{f(dx(-half))}" y="{f(dz(z_top))}" width="{f(2 * half * k)}" '
               f'height="{f((z_top - PLATE_TOP_Z) * k)}" fill="url(#hatch)" stroke="none"/>')
    hole = [(dx(-rd), dz(PLATE_TOP_Z)), (dx(-rd), dz(z_drill)), (DET_X, dz(z_point)), (dx(rd), dz(z_drill)),
            (dx(rd), dz(PLATE_TOP_Z))]
    out.append(f'<polygon points="{" ".join(f"{f(a)},{f(b)}" for a, b in hole)}" fill="#fff" stroke="#000" '
               f'stroke-width="{LINE}"/>')
    # outline of the section: boss face, top surface, break lines at the sides
    out += [line(dx(-half), dz(PLATE_TOP_Z), dx(-rd), dz(PLATE_TOP_Z)), line(dx(rd), dz(PLATE_TOP_Z), dx(half), dz(PLATE_TOP_Z)),
            line(dx(-half), dz(z_top), dx(half), dz(z_top)),
            line(dx(-half), dz(z_top), dx(-half), dz(PLATE_TOP_Z), THIN, "2 1"),
            line(dx(half), dz(z_top), dx(half), dz(PLATE_TOP_Z), THIN, "2 1")]
    # internal thread (ISO 6410): the minor diameter is the drilled wall (thick), the major diameter thin,
    # the end of the full thread a thick line across the major diameter
    out += [line(dx(-rm), dz(PLATE_TOP_Z), dx(-rm), dz(z_thread), THIN), line(dx(rm), dz(PLATE_TOP_Z), dx(rm), dz(z_thread), THIN),
            line(dx(-rm), dz(z_thread), dx(rm), dz(z_thread), LINE)]
    out.append(line(DET_X, dz(PLATE_TOP_Z) + 6.0, DET_X, dz(z_top) - 4.0, 0.18, "4 1 1 1"))
    # dimensions on the left: thread depth, drill depth, point height
    out += vdim(dx(-half) - 6.0, dz(PLATE_TOP_Z), dz(z_thread), f"{THREAD_DEPTH:.1f} min", ext_from=dx(-rm))
    out += vdim(dx(-half) - 16.0, dz(PLATE_TOP_Z), dz(z_drill), f"{TAP_DRILL_DEPTH:.1f}", ext_from=dx(-rd))
    out += vdim(dx(-half) - 26.0, dz(PLATE_TOP_Z), dz(z_point), f"{TAP_DRILL_DEPTH + TAP_DRILL_TIP:.2f} ref",
                ext_from=DET_X)
    # right: boss face to top surface, metal over the point
    out += vdim(dx(half) + 8.0, dz(PLATE_TOP_Z), dz(z_top), f"{z_top - PLATE_TOP_Z:.1f}", ext_from=dx(half), side=1)
    out += vdim(dx(half) + 18.0, dz(z_point), dz(z_top), f"{MIN_METAL:.2f} min", ext_from=DET_X, side=1, flat=True)
    # callouts below the face
    out += hdim(dx(-rd), dx(rd), dz(PLATE_TOP_Z) + 16.0, f"Ø{TAP_DRILL_D}", ext_from=dz(PLATE_TOP_Z))
    out += leader(dx(rm), dz(PLATE_TOP_Z + 1.2), dx(half) + 6.0, dz(PLATE_TOP_Z) + 9.0,
                  f"{THREAD} ▽{THREAD_DEPTH:.1f} min", 3.2)
    out += leader(dx(rd * 0.5), dz(z_drill + TAP_DRILL_TIP * 0.5), dx(-half) - 2.0, dz(z_top) - 6.0,
                  f"{TAP_DRILL_POINT:.0f}° drill point", 3.0, "end")
    out.append(text(dx(half) - 1.0, dz(z_top) - 1.2, "TOP SURFACE", 2.8, "end"))
    out.append(text(dx(-rm) - 2.0, dz(PLATE_TOP_Z) + 4.0, "BOSS FACE (C)", 2.8, "end"))
    out += [rect(dx(-half) - 11.0, dz(PLATE_TOP_Z) + 6.5, 5.0, 5.0, 0, THIN),
            text(dx(-half) - 8.5, dz(PLATE_TOP_Z) + 10.3, "C", 3.6, "middle", "bold"),
            line(dx(-half) - 8.5, dz(PLATE_TOP_Z) + 6.5, dx(-half) - 8.5, dz(PLATE_TOP_Z), THIN)]
    return out


# ---- Hole table, notes, title block -------------------------------------------------------------------
def hole_table(x, y):
    cols = [("HOLE", 13), ("X from A", 22), ("Y from B", 22), ("THREAD", 50), ("METAL OVER POINT", 32)]
    row_h = 5.2
    width = sum(w for _, w in cols)
    out = [text(x, y - 2.0, "HOLE TABLE (all 10 holes are already in the STEP as Ø2.5 × 5.7)", 3.6, weight="bold"),
           text(x, y + row_h * (len(HOLES) + 1) + 4.5, "Datums: A = left outer face, B = front outer face, "
                "C = the 10 boss faces (depths). Hole numbers: front row, middle, back row; left to right.", 2.9),
           rect(x, y, width, row_h * (len(HOLES) + 1), 0, THIN)]
    cx = x
    for name, w in cols:
        out.append(text(cx + 1.2, y + row_h - 1.5, name, 2.9, weight="bold"))
        cx += w
        if cx < x + width:
            out.append(line(cx, y, cx, y + row_h * (len(HOLES) + 1), THIN))
    for i, (label, hx, hy, metal) in enumerate(HOLES):
        ry = y + row_h * (i + 1)
        out.append(line(x, ry, x + width, ry, THIN if i else LINE * 0.8))
        cells = [label, f"{hx - OUTER_X0:.2f}", f"{hy - OUTER_Y0:.2f}", f"{THREAD} ▽{THREAD_DEPTH:.1f} min", f"{metal:.2f}"]
        cx = x
        for (_, w), cell in zip(cols, cells):
            out.append(text(cx + 1.2, ry + row_h - 1.5, cell, 3.0))
            cx += w
    return out


NOTES = [
    f"THREADS: 10 × {THREAD} in holes H1–H10, full thread {THREAD_DEPTH:.1f} deep min from the boss face (C). "
    f"Order page: Threads = YES.",
    f"Tap drill Ø{TAP_DRILL_D} × {TAP_DRILL_DEPTH:.1f} deep to full diameter, {TAP_DRILL_POINT:.0f}° point, as modelled. "
    f"DO NOT DRILL DEEPER: {THIN_LABELS} keep only {MIN_METAL:.2f} of metal over the point.",
    f"Only {RUNOUT:.1f} ({RUNOUT / PITCH:.1f} pitches) below the full thread: use a bottoming tap or a thread mill. "
    f"Do not shorten the thread: the M3 × 12 screw goes {SCREW_ENGAGEMENT:.1f} into it.",
    "ANODIZE: mask the 10 threads (or tap after anodizing). Check each with an M3-6H GO/NO-GO gauge after finishing.",
    "Material 6061-T6. Finish: bead blast, then anodize type II (colour as ordered).",
    "Break all sharp edges C0.2–0.3. The seam face and the 10 boss faces (C) clamp the plate: keep them flat, "
    "break their edges only.",
    f"Plate pocket 343.56 × 162.77, R4.3 corners: ±0.1. Seam face to boss faces (C): "
    f"{PLATE_TOP_Z - SPLIT_Z:.2f} ±0.02.",
    "Everything not dimensioned here: per case_top.step. Untoleranced dimensions: ISO 2768-m.",
]


def wrap(s, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def notes(x, y, chars=118):
    out = [text(x, y, "NOTES (units mm)", 3.6, weight="bold")]
    ly = y + 5.0
    for i, n in enumerate(NOTES):
        for j, ln in enumerate(wrap(n, chars)):
            out.append(text(x, ly, f"{i + 1}." if j == 0 else "", 3.0))
            out.append(text(x + 5.0, ly, ln, 3.0))
            ly += 4.0
        ly += 0.8
    return out


def title_block():
    w, h = 150.0, 44.0
    x, y = SHEET_W - MARGIN - w, SHEET_H - MARGIN - h
    rows = [
        ("PART", "TOP FRAME — case_top (upload with case_top.step)"),
        ("PROJECT", f"alps75-zug {REVISION} — aluminium case"),
        ("MATERIAL", "Aluminium 6061-T6"),
        ("FINISH", "Bead blast + anodize type II, threads masked"),
        ("TOLERANCES", "ISO 2768-m unless noted"),
        ("SCALE", "1:2 (plan), 5:1 (detail)  —  units mm  —  A3"),
        ("QTY / DATE", f"1  —  {DRAWING_DATE}  —  sheet 1/1"),
    ]
    rh = h / len(rows)
    out = [rect(x, y, w, h, 0, LINE)]
    for i, (k, v) in enumerate(rows):
        ry = y + i * rh
        if i:
            out.append(line(x, ry, x + w, ry, THIN))
        out.append(text(x + 1.5, ry + rh - 1.8, k, 2.6, weight="bold"))
        out.append(text(x + 25.0, ry + rh - 1.8, v, 3.0))
    out.append(line(x + 23.5, y, x + 23.5, y + h, THIN))
    return out


def sheet_svg():
    body = [rect(MARGIN / 2, MARGIN / 2, SHEET_W - MARGIN, SHEET_H - MARGIN, 0, 0.7)]
    body += plan_view()
    body += detail()
    body += hole_table(MARGIN + 4.0, 152.0)
    body += notes(MARGIN + 4.0, 222.0)
    body += title_block()
    defs = ('<defs><pattern id="hatch" width="1.6" height="1.6" patternUnits="userSpaceOnUse" '
            'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="1.6" stroke="#000" stroke-width="0.18"/>'
            '</pattern></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(SHEET_W)}mm" height="{f(SHEET_H)}mm" '
            f'viewBox="0 0 {f(SHEET_W)} {f(SHEET_H)}">{defs}<rect width="100%" height="100%" fill="#fff"/>'
            + "\n".join(body) + "</svg>")


def write_pdf(svg, out):
    html = (f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>@page {{ size: {f(SHEET_W)}mm {f(SHEET_H)}mm; "
            "margin: 0 } html, body { margin: 0; padding: 0 } svg { display: block }</style></head>"
            f"<body>{svg}</body></html>")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "sheet.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={tmp}/profile",
                        f"--print-to-pdf={out}", page.as_uri()], check=True, capture_output=True, timeout=120)
    print(f"wrote {out}")


if __name__ == "__main__":
    svg = sheet_svg()
    if "--svg" in sys.argv:    # for a quick look: write the SVG next to the PDF instead of printing it
        OUT.with_suffix(".svg").write_text(svg, encoding="utf-8")
        print(f"wrote {OUT.with_suffix('.svg')}")
    else:
        write_pdf(svg, OUT)
