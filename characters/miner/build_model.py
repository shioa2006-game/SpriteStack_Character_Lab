"""Boro's thick domed pit helmet and wide-set mine boots. Also the base for Dan."""
from characters.guild_tailoring import bar, ell, legs, sleeve
from characters.resident_tailoring import face, jacket
from characters.voxel_shapes import Volume, model_cli


def build(config):
    v = Volume(config)
    legs(v, "trousers", "trousers", "boots", "leather", (1.94,1.52,1.55,1.12), (1.57,2.04), .53)
    ell(v, (0,0,11.8), (3.65,2.40,2.60), "trousers", "pelvis", 2.55)
    shirt = jacket(v,12.10,18.67,(3.36,4.18),2.48,"jacket")
    v.paint(shirt & (v.z < 13.15),"leather","chest")
    # Dark shoulder yoke and square pocket flaps break up the broad grey chest.
    v.paint(shirt & (v.z > 17.44+.12*v.x**2),"yoke","chest")
    for sign in (-1,1):
        flap = shirt & (v.y>1.5) & (abs(v.x-sign*1.79)<1.04) & (abs(v.z-16.22)<.44)
        v.paint(flap,"yoke","chest")
    for side in ("R","L"):
        sleeve(v, side, "jacket", "yoke", 1.88, 1.53, .20)
    h = face(v, (3.45,2.77,3.04), 7, 1.43, .98)
    moustache = h.oval((0,2.68,-.95),(1.44,.62,.47), 2.6)
    h.paint(moustache,"hair","head")
    bar(h,(-.70,2.58,-1.59),(.59,2.62,-1.58),.35,"mouth","head")
    ell(h,(0,.12,1.99),(3.89,3.38,.66),"rim","head",2.65)
    dome = h.oval((0,-.12,2.04),(3.58,3.05,3.44)) & (h.z>1.83)
    h.paint(dome,"helmet","head")
    h.paint(dome & (abs(h.x)<.50) & (h.z>3.44), "ridge","head")
    ell(h,(0,2.91,2.81),(.94,.44,.90),"rim","head")
    ell(h,(0,3.18,2.83),(.64,.34,.62),"ridge","head")
    return v.material, v.part


if __name__ == "__main__":
    model_cli(build, __file__)
