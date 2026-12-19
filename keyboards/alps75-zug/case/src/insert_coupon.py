"""Practice piece for the heat-set inserts: four copies of the top frame's insert boss in a 30 x 30 x 15 mm block.

Print it with the case, in the top frame's material, settings and orientation (rim down): how tightly
an insert fits depends on all three.
"""
from cadgen import srgb, step

from lib.case_geom import make_insert_coupon


@step(out="../STEP/insert_coupon.step")
def insert_coupon():
    part = make_insert_coupon()
    part.color = srgb("#3A3F47")
    return part


if __name__ == "__main__":
    insert_coupon()
