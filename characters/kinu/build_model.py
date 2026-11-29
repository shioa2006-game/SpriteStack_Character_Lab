"""Kinu, the young escort in a face-framing ash-grey hood."""
from characters.grey_wolves import escort
from characters.resident_variant import variant_cli
from characters.rico.build_model import scout_face, sleeves, travel_clothes, travel_hood
from characters.voxel_shapes import Volume

COLORS = {
    "moss": "kinu.g 5c5968 83818e a7a7b4",
    "forest": "kinu.G 423f4e 625f6c 84828f",
    "binding": "kinu.j 817d89 a5a4b1 c0bdc5",
    "copper": "kinu.h 382b28 574139 806254",
    "linen": "kinu.u 8d7e6b b8aa92 d6c6ab",
}

def configure(c, q):
    escort(c, q, source=__file__, retained={"moss","forest","copper","linen","skin","right eye","left eye",
                          "shorts","leather","suede","brass"},
           cloth=[("binding","hood")], elbow=(3.89, .03, 13.85), hand=(3.96,.71,10.94),
           fps=10, stride=.74, swing=.86,
           eyes={"right eye":1,"left eye":1}, garment=("hood","head",["moss","forest","binding"],8))
    c["walk"]["secondary"] = c["walk"]["secondary"][:1]
    c["walk"]["secondary"][0].update(name="capelet hem", tip=[0,-4,11.1])

def build(config):
    v = Volume(config)
    oval, rod, paint = v.oval, v.rod, v.paint
    travel_clothes(v)
    sleeves(v)
    v.cloak(17.9, 11.05, 3.55, 3.83, -1.95, "moss", "forest")
    collar = oval((0,-.25,17.57), (3.89,2.65,1.58))
    paint(collar, "forest", "chest")
    for side in (-1,1):
        paint(rod((side*3.03,.23,18.12), (side*.48,2.25,16.64), .88,.59), "moss", "chest")
    paint(oval((.43,2.52,16.48), (.57,.48,.62)), "brass", "chest")
    scout_face(v)
    travel_hood(v, "binding")
    # The cheek welts turn into the collar. The rear fold hangs free of the shoulders.
    for side in (-1,1):
        paint(rod((side*2.46,1.71,23.47), (side*2.97,1.32,19.20), .64,.53), "binding", "head")
    fall = oval((.10,-1.14,21.37), (3.44,2.84,3.47))
    paint(fall & (v.y < -.70) & (v.z > 17.90+.55*abs(v.x-.4)), "moss", "head")
    paint(rod((-.56,-2.73,23.70), (1.04,-4.59,17.91), 1.92,.43), "moss", "head")
    paint(rod((-.36,-3.42,23.14), (1.04,-4.64,18.04), .84,.30), "forest", "head")
    return v.material, v.part

if __name__ == "__main__":
    variant_cli(__file__, "rico", build, COLORS, configure=configure)
