"""Hiba's saffron shawl wraps across the back of an indigo robe."""
from characters.elder.build_model import build
from characters.resident_variant import variant_cli


COLORS = {
    "robe": "PAL.V 293955 415987 657ca2",
    "border": "PAL.V 303c59 526986 7990aa",
    "shawl": "PAL.K bb8836 e6b348 f9d57b"
}


def shawl_check(config, quality):
    views = ["NW", "N", "NE"]
    quality["visibility"].append({"label": "back shawl", "part": "chest", "materials": ["shawl"],
                                  "min_px": 32, "directions": views})
    quality["loop_visibility"].append({"feature": "back shawl", "rows": views, "min_px": 32})


if __name__ == "__main__":
    variant_cli(__file__, "elder", build, COLORS, configure=shawl_check)
