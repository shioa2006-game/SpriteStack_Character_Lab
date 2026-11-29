"""Mitsu wears his father's navy and a bright persimmon jacket."""
from characters.kid.build_model import build
from characters.resident_variant import variant_cli


COLORS = {
    "cap": "mitsu.r 233a56 395673 607f97",
    "capband": "mitsu.r 263144 354559 485d76",
    "hair": "mitsu.h 221c21 382a28 55413a",
    "jacket": "mitsu.u aa6939 d89040 f1b965",
    "edging": "mitsu.u 895333 b7773a dba056",
    "trousers": "mitsu.v 413538 5a4a3a 836a53"
}


if __name__ == "__main__":
    variant_cli(__file__, "kid", build, COLORS, {"yellow jacket": "orange jacket"})
