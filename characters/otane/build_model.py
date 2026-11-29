"""Otane ties a plum kerchief over dark hair for the lakeside reunion."""
from characters.turu.build_model import dress_and_kerchief
from characters.voxel_shapes import Volume
from characters.resident_variant import variant_cli


COLORS = {
    "hair": "otane.% 2f272a 413131 574544",
    "scarf": "otane.r 61496e 846792 a98ab1",
    "selvedge": "otane.R 504059 705778 947998",
    "coat": "otane.V 425167 5a6a8a 8291a3",
    "collar": "otane.V 394555 516479 75889a",
    "apron": "otane.0 b4aa98 e0d8c8 f2ebda",
    "tie": "otane.0 a69e92 cdc3b1 e3dac8"
}


def build(config):
    v = Volume(config)
    h = dress_and_kerchief(v)
    # Tuck the centre fringe under the cloth, leaving the dark temple locks.
    forehead = (h.y > .91) & (abs(h.x) < 2.29) & (h.z > .80) & (h.z < 2.84)
    h.paint(forehead & (h.material == h.colors["hair"]), "skin", "head")
    return v.material, v.part


if __name__ == "__main__":
    variant_cli(__file__, "turu", build, COLORS)
