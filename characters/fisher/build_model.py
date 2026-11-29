"""Gohei wears a navy lake hat and an unbleached fishing shirt."""
from characters.hans.build_model import build
from characters.resident_variant import variant_cli


COLORS = {
    "straw": "fisher.$ 233a56 395673 607f97",
    "weave": "fisher.$ 394f68 58748d 7893a4",
    "hatband": "fisher.$ 242d40 333d50 495369",
    "underbrim": "fisher.$ 203247 2d425a 425a71",
    "jacket": "fisher.g 9b8b70 c8b890 e5d9ba",
    "trim": "fisher.g 81705b a09174 c4b396",
    "trousers": "fisher.v 504138 7a5a3a 967751"
}


if __name__ == "__main__":
    variant_cli(__file__, "hans", build, COLORS, {"green shirt": "linen shirt"})
