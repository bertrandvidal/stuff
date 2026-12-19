"""Top frame of the alps75-zug case (print in PC or ABS, top face up is NOT recommended: print upside down)."""
from cadgen import srgb, step

from lib.case_geom import make_top_frame


@step(out="../STEP/case_top.step")
def case_top():
    # the finished frame: the sacrificial tie bars are only in the print file (export_stl.py)
    part = make_top_frame(tie_bars=False)
    part.color = srgb("#3A3F47")
    return part


if __name__ == "__main__":
    case_top()
