"""Full stack: bottom case, PCB + Pico, plate, top frame and keycap envelope, all in the shared frame."""
from cadgen import build123d as bd
from cadgen import srgb, step

from case_bottom import case_bottom
from keycaps import keycaps
from lib.case_geom import make_top_frame
from pcb import pcb
from plate import plate


def finished_top_frame():
    """The top frame with its sacrificial tie bars cut out. Not written to a file of its own on purpose:
    the only top-frame file is STL/case_top.stl, the one to print, so the two can't be mixed up."""
    part = make_top_frame(tie_bars=False)
    part.color = srgb("#3A3F47")
    return part


@step(out="../STEP/assembly.step")
def assembly():
    parts = [case_bottom(), pcb(), plate(), finished_top_frame(), keycaps()]
    for p, name in zip(parts, ["bottom_case", "pcb_assembly", "plate", "top_frame", "keycaps"]):
        p.label = name
    return bd.Compound(children=parts, label="alps75_zug_case")


if __name__ == "__main__":
    assembly()
