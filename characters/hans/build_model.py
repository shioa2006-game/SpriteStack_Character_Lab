"""Hans in a ventilated straw sunhat, open-collared shirt and field trousers."""
import numpy as np

from characters.guild_tailoring import bar, ell, legs, sleeve
from characters.resident_tailoring import face, jacket
from characters.voxel_shapes import Volume, model_cli


def build(config):
    v = Volume(config)
    legs(v, "trousers", "trousers", "boots", "leather", (1.64,1.31,1.28,.91), (1.41,1.88), .35)
    ell(v, (0,0,12.25), (3.04,2.13,2.35), "trousers", "pelvis", 2.5)
    shirt = jacket(v, 12.65, 20.1, (2.94,3.60), 2.04, "jacket")
    v.paint(shirt & (v.z < 13.36), "leather", "chest")
    v.paint(shirt & (v.y > .96) & (abs(v.x-.24)<.27), "trim", "chest")
    pocket = shirt & (v.y>1.35) & (abs(v.x-1.66)<.88) & (abs(v.z-16.85)<.94)
    v.paint(pocket, "trim", "chest")
    for side in ("R","L"):
        sleeve(v, side, "jacket", "trim", 1.55, 1.07, .28)
    for sign in (-1,1):
        bar(v, (sign*1.78,.98,20.67), (sign*.36,2.11,19.10), .52, "trim", "chest")
    h = face(v, (3.08,2.55,3.16), 8, 1.28, .85)
    cheek = (abs(h.x) > 1.55) & (h.y > .35) & (h.z < .45) & (h.z > -1.65)
    h.paint(cheek & (h.material == h.colors["skin"]), "cheek", "head")
    # The brim rises at the front to uncover the eyes; the back shades the nape.
    radial = np.hypot(h.x/6.75, h.y/5.58)
    mid = 2.73 + .60*np.clip(h.y/5.58,-1,1) - .60*radial**2
    # The side edges turn up just enough to expose the shadow above the cheek.
    mid += .65 * (h.x/6.75)**4
    brim = (radial < 1) & (abs(h.z-mid) < .43)
    h.paint(brim, "straw", "head")
    h.paint(brim & (radial > .80), "weave", "head")
    lip = .34 * np.clip((radial-.70)/.14, 0, 1)
    h.paint(brim & (h.z < mid+lip), "underbrim", "head")
    crown = h.oval((0,-.10,2.81), (3.43,2.97,2.50), 2.6) & (h.z>2.02)
    h.paint(crown, "straw", "head")
    h.paint(crown & (h.z < 3.44), "hatband", "head")
    return v.material, v.part


if __name__ == "__main__":
    model_cli(build, __file__)
