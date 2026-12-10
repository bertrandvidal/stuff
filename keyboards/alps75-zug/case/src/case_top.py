"""Top frame of the alps75-zug case (CNC-machined 6061-T6, in two setups: seam face, then top face)."""
from cadgen import srgb, step

from lib.case_geom import make_top_frame


@step(out="../STEP/case_top.step")
def case_top():
    part = make_top_frame()
    part.color = srgb("#3A3F47")
    return part


if __name__ == "__main__":
    case_top()
