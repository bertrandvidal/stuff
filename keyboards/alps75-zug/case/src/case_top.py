"""Top frame of the alps75-zug case (print in PA12-CF, FDM, rim down).

The top isn't flat (front bezel, ramp, back plateau). Upside down it would rest on the plateau only, with
supports on the visible faces; rim down, they stay inside, on hidden ones.
"""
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
