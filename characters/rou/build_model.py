"""Rou, leader of the Grey Wolves. A short wolfskin over a belted travelling coat."""
import numpy as np

from characters.gard.build_model import bearded_face, broad_chest, sturdy_legs
from characters.grey_wolves import escort
from characters.resident_variant import variant_cli
from characters.voxel_shapes import Volume

COLORS = {
    "coat": "rou.R 383741 595865 777784",
    "pelt": "rou.W 555460 85848d aaa9b0",
    "underfur": "rou.r 474550 676573 90909b",
    "guard hair": "rou.w 777480 aaa9b2 c7c6cd",
    "silver hair": "rou.O 39343b 595058 80777c",
    "beard light": "rou.o 544a50 786a6d 96898a",
}

def configure(c, q):
    escort(c, q, source=__file__, retained={"gold", "leather", "skin", "eyes", "silver hair", "beard light"},
           cloth=[("coat", "coat"), ("pelt", "fur"), ("underfur", "fur"), ("guard hair", "fur")],
           elbow=(6.58, .05, 18.55), hand=(6.66, .83, 14.42), fps=8, stride=1.0, swing=.68,
           eyes={"eyes": 2}, garment=("shoulder fur", "chest", ["pelt", "underfur", "guard hair"], 10))
    hem = c["walk"]["secondary"][0]
    hem.update(name="wolfskin hem", materials=["pelt", "underfur", "guard hair"], tip=[0,-4,12.5])

def build(config):
    v = Volume(config)
    oval, rod, paint = v.oval, v.rod, v.paint
    x, y, z = v.x, v.y, v.z
    sturdy_legs(v, "coat", "leather", "leather")
    paint(oval((0, 0, 13.35), (4.85, 3.18, 3.0)), "coat", "pelvis")
    paint(broad_chest(v), "coat", "chest")
    paint(oval((0, .04, 15.0), (4.95, 3.40, .84), 3.2), "leather", "pelvis")
    paint(oval((.5, 3.23, 15.0), (1.03, .54, .67), 4), "gold", "pelvis")
    for side, s in (("R", -1), ("L", 1)):
        shoulder, elbow, hand = (v.joints[n+"_"+side] for n in ("shoulder","elbow","hand"))
        paint(rod(shoulder, elbow, 1.92, 1.53), "coat", "upper_"+side)
        paint(rod(elbow, hand, 1.40, 1.01), "coat", "fore_"+side)
        paint(rod(elbow+.46*(hand-elbow), hand, 1.36, 1.08), "leather", "fore_"+side)
        paint(oval(hand+[0,.12,-.36], (1.09, 1.02, 1.43)), "skin", "hand_"+side)
    # A curved, hip-length hide, with a scalloped ruff laid OVER the sleeves.
    panel = v.cloak(24.75, 12.35, 6.45, 5.15, -2.95, "pelt", "underfur")
    paint(panel & (z < 14.2+.22*np.abs(x)), "underfur", "chest")
    ruff = oval((0, -.55, 23.55), (7.65, 3.78, 2.85), 2.15)
    opening = (y > .54) & (np.abs(x) < 1.42+.40*(25-z))
    paint(ruff & ~opening, "pelt", "chest")
    for side in (-1, 1):
        for dx, start, end, color in [(5.65, 24.7, 20.45, "guard hair"),
                                      (4.20, 24.3, 18.98, "pelt"),
                                      (2.95, 24.6, 20.65, "guard hair")]:
            paint(rod((side*dx, .96, start), (side*(dx+.64), 2.84, end), 1.30, .33), color, "chest")
        paint(rod((side*3.5, 2.05, 22.7), (-.8, 3.31, 21.7), .53), "leather", "chest")
    # Overlapping rear locks break up the ruff into broad tufts at game scale.
    for dx in (-5.4, -2.65, .35, 3.35, 5.55):
        sy = -3.25+.035*dx**2
        paint(rod((dx, sy, 24.55), (dx*.90-.50, sy-.54, 19.9+.22*abs(dx)),
                  1.48, .21), "guard hair", "chest")
    paint(oval((-.83, 3.28, 21.67), (.74,.54,.74)), "gold", "chest")
    bearded_face(v)
    crown = oval((0, -.37, 28.90), (3.65, 3.17, 3.04))
    paint(crown & (z > 28.70+.43*y+.15*x), "silver hair", "head")
    for dx in (-1.65,.30,1.80):
        paint(rod((dx,1.28,30.72), (dx-.48,-1.75,31.85-.17*abs(dx)),
                  .91,.44), "beard light", "head")
    return v.material, v.part

if __name__ == "__main__":
    variant_cli(__file__, "gard", build, COLORS, configure=configure)
