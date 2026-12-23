"""Label every key on F.Silkscreen, so the right switch and cap go in the right place.

This edits ../alps75-zug.kicad_pcb in place; it is not part of export.sh. It needs
KiCad's own Python, for the pcbnew module:

  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 key_labels.py

Each switch is looked up by its matrix position in the schematic, never by its SW
number, and gets one text centred on its body. Keys wider than 1u carry their width,
from the KLE layout, on a second line. The switch covers its label once it is fitted.

The texts live in one group named "key-labels", which every run replaces. Their UUIDs
derive from the switches' own, so running it twice gives the same board.
"""

import os
import sys
import uuid

import pcbnew
from pcbnew import FromMM, F_Cu, F_Fab, F_SilkS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "firmware", "tools"))
from extract_matrix import from_kle, from_schematic  # noqa: E402

PCB = os.path.join(ROOT, "alps75-zug.kicad_pcb")
GROUP = "key-labels"

MAX_HEIGHT, MIN_HEIGHT = 2.0, 1.0  # text height; long labels shrink until they fit
THICKNESS = 0.15  # of the height: 0.3 mm at full size, and JLCPCB's 0.15 mm limit at 1 mm
CLEARANCE = 0.3  # from the label to the switch's pads and to its body outline

# (row, col) -> name. ASCII only: the KiCad font may lack arrows.
LABELS = {
    (row, col): name
    for row, names in enumerate((
        dict(enumerate("Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 F13 F14 F15 Del".split())),
        {**dict(enumerate("` 1 2 3 4 5 6 7 8 9 0 - = Delete".split())), 15: "Play", 16: "Home"},
        {**dict(enumerate("Tab Q W E R T Y U I O P [ ] \\".split())), 15: "Vol+", 16: "PgUp"},
        {**dict(enumerate("Caps A S D F G H J K L ; '".split())), 13: "Return", 15: "Vol-", 16: "PgDn"},
        {0: "Shift", **dict(enumerate("Z X C V B N M , . /".split(), 2)), 13: "Shift", 15: "Up", 16: "End"},
        {0: "Ctrl", 1: "Opt", 3: "Cmd", 7: "Space", 10: "Opt", 12: "Fn", 13: "Ctrl",
         14: "Left", 15: "Down", 16: "Right"},
    ))
    for col, name in names.items()
}


def label_texts():
    """Switch reference -> label, checked so that no key is missing or labelled twice."""
    matrix, kle = from_schematic()["matrix"], from_kle()
    if len(set(matrix.values())) != len(matrix):
        sys.exit("two switches share a matrix position in the schematic")
    if not set(matrix.values()) == set(kle) == set(LABELS):
        odd = set(matrix.values()) ^ set(LABELS) | set(kle) ^ set(LABELS)
        sys.exit(f"the schematic, the KLE layout and LABELS disagree at {sorted(odd)}")
    return {ref: LABELS[rc] + (f"\n{kle[rc]['w']:g}u" if kle[rc]["w"] > 1 else "")
            for ref, rc in matrix.items()}


def outline(item, layer, clearance=0):
    # As polygons: Collide() between the text's and the pads' own (compound) shapes misses overlaps.
    poly = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(poly, layer, clearance, FromMM(0.005), pcbnew.ERROR_OUTSIDE)
    return poly


def fits(text, pads, body):
    grown = outline(text, F_SilkS, FromMM(CLEARANCE))
    if not body.Contains(grown.BBox()):
        return False
    grown.BooleanIntersection(pads)
    return grown.OutlineCount() == 0


def make_label(board, switch, label):
    body = pcbnew.BOX2I()  # the switch body, on F.Fab, and its centre
    for item in switch.GraphicalItems():
        if item.GetLayer() == F_Fab and item.Type() == pcbnew.PCB_SHAPE_T:
            body.Merge(item.GetBoundingBox())
    centre = body.GetCenter()
    pads = pcbnew.SHAPE_POLY_SET()
    for pad in switch.Pads():
        pads.Append(outline(pad, F_Cu))

    text = pcbnew.PCB_TEXT(board)
    text.SetLayer(F_SilkS)
    text.SetText(label)
    text.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    text.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    text.SetTextPos(centre)
    text.SetTextAngleDegrees(0)  # upright on the rotated F-row switches too
    for tenths in range(round(MAX_HEIGHT * 10), round(MIN_HEIGHT * 10) - 1, -1):
        size = tenths / 10
        text.SetTextSize(pcbnew.VECTOR2I(FromMM(size), FromMM(size)))
        text.SetTextThickness(FromMM(round(size * THICKNESS, 3)))
        if fits(text, pads, body):
            break
    else:
        sys.exit(f"{switch.GetReference()}: {label!r} doesn't fit, even at {MIN_HEIGHT} mm")
    text.SetUuid(pcbnew.KIID(str(uuid.uuid5(uuid.UUID(switch.m_Uuid.AsString()), GROUP))))
    return text


def remove_previous_run(board):
    for group in list(board.Groups()):
        if group.GetName() == GROUP:
            for item in list(group.GetItems()):
                board.Delete(item)
            board.Delete(group)


def main():
    texts = label_texts()
    board = pcbnew.LoadBoard(PCB)
    switches = {fp.GetReference(): fp for fp in board.GetFootprints() if fp.GetReference().startswith("SW")}
    if set(switches) != set(texts):
        sys.exit(f"the board and the schematic have different switches: {sorted(set(switches) ^ set(texts))}")

    remove_previous_run(board)
    group = pcbnew.PCB_GROUP(board)
    group.SetName(GROUP)
    group.SetUuid(pcbnew.KIID(str(uuid.uuid5(uuid.UUID(switches["SW1"].m_Uuid.AsString()), GROUP + "-group"))))
    board.Add(group)
    sizes = {}
    for ref, label in texts.items():
        text = make_label(board, switches[ref], label)
        board.Add(text)
        group.AddItem(text)
        sizes.setdefault(pcbnew.ToMM(text.GetTextHeight()), []).append(label.replace("\n", "/"))

    board.Save(PCB)
    print(f"{len(texts)} labels")
    for size, labels in sorted(sizes.items(), reverse=True):
        print(f"  {size:.1f} mm: {' '.join(sorted(labels))}")


if __name__ == "__main__":
    main()
