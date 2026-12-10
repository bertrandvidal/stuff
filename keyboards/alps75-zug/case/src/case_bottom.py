"""Bottom case of the alps75-zug case (CNC-machined 6061-T6, in two setups: seam face, then bottom face)."""
from cadgen import srgb, step

from lib.case_geom import make_bottom_case


@step(out="../STEP/case_bottom.step")
def case_bottom():
    part = make_bottom_case()
    part.color = srgb("#4A515C")
    return part


if __name__ == "__main__":
    case_bottom()
