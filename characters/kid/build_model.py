"""Peck looking up from beneath a floppy red cap."""
from characters.guild_tailoring import bar, ell, legs, sleeve
from characters.resident_tailoring import face, jacket
from characters.voxel_shapes import Volume, model_cli


def build(config):
    v = Volume(config)
    legs(v, "trousers", "trousers", "boots", "leather", (1.19,1.04,.95,.76), (1.02,1.44), .13)
    ell(v, (0,0,7.6), (2.39,1.77,1.86), "trousers", "pelvis", 2.6)
    shirt = jacket(v, 8.04, 12.82, (2.54,2.42), 2.02, "jacket")
    v.paint(shirt & (v.z < 8.8), "edging", "chest")
    for z in (9.88,11.70):
        ell(v,(0,2.03,z),(.42,.31,.40),"edging","chest")
    for side in ("R","L"):
        sleeve(v, side, "jacket", "edging", 1.12, .78, .49)
    h = face(v, (2.95,2.39,2.78), 14, 1.22, .54)
    for sign in (-1,1):
        bar(h,(sign*2.36,1.14,1.35),(sign*2.70,1.18,.24),.47,"hair","head")
    ell(h,(0,-.20,1.95),(3.21,2.70,1.02),"capband","head",2.9)
    ell(h,(-.52,-.40,2.74),(3.35,2.75,1.69),"cap","head")
    ell(h,(-1.38,-.82,3.70),(1.70,1.67,.96),"cap","head")
    ell(h,(-1.67,-1.07,4.33),(.62,.64,.49),"capband","head")
    return v.material, v.part


if __name__ == "__main__":
    model_cli(build, __file__)
