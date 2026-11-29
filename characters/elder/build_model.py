"""Yoshino leans lightly on a forked walking staff held in the right hand."""
from characters.guild_tailoring import bar, ell, legs, sleeve
from characters.resident_tailoring import face, jacket, long_skirt
from characters.voxel_shapes import Volume, model_cli


def build(config):
    v = Volume(config)
    legs(v, "robe", "robe", "boots","leather",(1.31,1.10,1.0,.70),(1.16,1.60),.21)
    long_skirt(v, 11.2, 2.25, (2.89,2.02), (4.37,3.12), "robe","border")
    shirt = jacket(v, 11.35, 17.62, (2.96,3.02), 2.14, "robe")
    v.paint(shirt & (v.y>1.2) & (abs(v.x-.70)<.44), "border","chest")
    shawl = v.oval((0,-.04,17.43),(3.70,2.52,2.54),2.4)
    shawl &= v.z > 15.58 + .22*v.x + .25*v.y
    v.paint(shawl, "shawl", "chest")
    v.paint(shawl & (v.z < 16.21+.22*v.x+.25*v.y),"border","chest")
    for side in ("R","L"):
        sleeve(v, side, "robe", "shawl", 1.36, 1.03, .72)
    h = face(v, (2.98,2.57,3.21), 8, 1.24, 1.12)
    h.paint((h.material == h.colors["hair"]) & (h.z < -1.12), "skin", "head")
    # The centre part and gathering at the nape are visible above the shawl.
    for sign in (-1,1):
        # Keep the soft cheek crease outside and below the dark iris.
        bar(h, (sign*2.04,2.41,-.12), (sign*2.36,2.16,-.38), .29, "crease", "head")
        bar(h,(sign*.60,.32,3.03),(sign*2.63,.54,1.79),.75,"silver","head")
        bar(h,(sign*2.71,.60,1.63),(sign*2.92,.06,-.67),.58,"silver","head")
    ell(h,(0,-2.34,.35),(2.14,1.24,1.42),"hair","head")
    ell(h,(0,-2.89,.36),(1.36,.92,1.06),"silver","head")
    grip = v.joints["hand_R"]
    foot = v.joints["staff_tip"]
    crook = grip + [-.30,.25,4.35]
    bar(v,foot,grip,.57,"wood","staff",.68)
    bar(v,grip,crook,.68,"wood","staff",.79)
    bar(v,crook,crook+[.88,-.12,.84],.79,"wood","staff",.60)
    bar(v,foot,foot+[.03,0,1.18],.61,"ferrule","staff")
    # Fingers curl over the visitor-facing side; the shaft passes through the palm.
    bar(v,grip+[.55,-.57,0],grip+[.75,.51,.14],.55,"skin","hand_R")
    bar(v,grip+[-.52,-.52,.13],grip+[-.62,.45,.06],.42,"skin","hand_R")
    ell(v,grip+[.03,.55,.10],(.78,.50,.71),"skin","hand_R",2.5)
    return v.material, v.part


if __name__ == "__main__":
    model_cli(build, __file__)
