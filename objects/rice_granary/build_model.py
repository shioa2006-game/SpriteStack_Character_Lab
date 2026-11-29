import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    b = v.box
    geometry = spec["geometry"]
    deck_x, deck_y = (size / 2 for size in geometry["deck_size_xy"])
    post_x, post_y = (size / 2 for size in geometry["post_spacing_xy"])
    floor = geometry["deck_top_z"]
    door_x, door_y, _ = spec["views"]["idle"]["placement"]["points_xyz"]["door"]

    # Four stone footings with narrow timber posts and rodent guards.
    for cx in (-post_x, post_x):
        for cy in (-post_y, post_y):
            b(cx-1.75, cx+1.75, cy-1.75, cy+1.75, 0, 2, "stone", "store")
            b(cx-1.25, cx+1.25, cy-1.25, cy+1.25, 2, floor-1, "beam", "store")
            b(cx-2, cx+2, cy-2, cy+2, 4.5, 5.5, "stone", "store")

    # The stair fits into a notch in the apron; the treads meet an open landing.
    stair = (abs(x-door_x) < 3) & (y >= 5.5)
    deck = (abs(x) < deck_x) & (abs(y) < deck_y) & (z >= floor-2) & (z < floor)
    v.paint(deck & ~stair, "beam", "store")
    v.finish(deck & ~stair & (z >= floor-.5), "trim")
    stringer_top = floor - 1 - (y-5.5)*1.5
    stringers = stair & (abs(x-door_x) >= 2) & (y < 11.5)
    v.paint(stringers & (z >= 0) & (z >= stringer_top-2) & (z < stringer_top), "beam", "store")
    for i in range(3):
        back = 5.5 + i*2
        top_z = floor - 3*(i+1)
        b(door_x-3, door_x+3, back, back+2, top_z-1, top_z, "trim", "store")

    # Recess the loading bay and park its banded shutter against the left jamb.
    facade = (abs(x) < deck_x-1.5) & (y >= -deck_y+2) & (y < door_y)
    bay = (abs(x-door_x) < 4.5) & (y >= door_y-2.5) & (z < 31)
    wall = facade & (z >= floor) & (z < 34) & ~bay
    v.paint(wall, "oak", "store")
    v.finish(wall & ((z-floor)%4 < .5), "beam")
    v.finish(wall & (abs(x) >= deck_x-2) & (abs(z-22-1.2*y) < .8), "trim")
    for cx in (-deck_x+2, deck_x-2):
        for cy in (-deck_y+2.5, door_y-.5):
            b(cx-1, cx+1, cy-1, cy+1, floor, 34, "beam", "store")
    b(door_x-4.5, door_x+4.5, door_y-3, door_y-2.5, floor, 31, "interior", "store")
    b(door_x-5, door_x+5, door_y, door_y+1, 31, 33, "beam", "store")
    b(door_x-5.5, door_x-1.5, door_y, door_y+.5, floor, 31, "trim", "store")
    for strap_z in (floor+2, 28):
        b(door_x-5.5, door_x-1.5, door_y+.5, door_y+1, strap_z, strap_z+1, "iron", "store")
    # Low hipped straw roof with binding courses and a short ridge.
    top=50.5-1.45*np.maximum(abs(y),abs(x)-6)
    roof=(abs(x)<14)&(abs(y)<11.5)&(z>=32.5)&(z<top)
    v.paint(roof,"thatch","roof")
    v.finish(roof & ((top-23)%3.6<.8),"straw")
    b(-6.5,6.5,-1,1,49.5,51,"oak","roof")
    # Flatten the two packed ends and bind each cylinder with two rope hoops.
    stack = [(1.5, 8, floor+3), (8.5, 6.5, floor+3), (5, 7.25, floor+7.75)]
    for i, (cx, cy, cz) in enumerate(stack, 1):
        along = y - cy
        section = ((x-cx)/3.1)**2 + ((z-cz)/3.05)**2
        bale = (section + (along/3)**6 < 1) & (v.parts == 0)
        v.paint(bale, "rice_straw", f"bale{i}")
        v.finish(bale & (z < cz-1.5), "thatch")
        v.finish(bale & (abs(abs(along)-1.25) <= .5), "cord")
        knot = (abs(along) > 2.25) & (abs(x-cx) < 1) & (abs(z-cz) < .75)
        v.finish(bale & knot, "cord")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
