"""Hanzo, the checkpoint keeper, in a short belted wrap coat with empty hands."""
from characters.guild_tailoring import bar, ell, sleeve
from characters.resident_variant import variant_cli
from characters.tonbo.build_model import stocky_body, stocky_face, stocky_legs
from characters.voxel_shapes import Volume


COLORS = {
    "coat": "hanzo.c 655a4c 8a7a60 ac9c81",
    "sash": "hanzo.5 33404d 485b69 677986",
    "linen": "hanzo.m a69d92 c8c0b0 e8ddc5",
    "beard": "hanzo.5 333337 484247 605950",
    "lock": "hanzo.5 454046 5b5350 746963",
}


def configure(config, quality):
    palette = config["model"]["palette"]
    palette[:] = [entry for entry in palette if entry["name"] not in ("apron", "iron", "edge", "brass")]
    palette.extend({"name": name, "group": name} for name in ("coat", "sash"))
    next(entry for entry in palette if entry["name"] == "welt")["group"] = "hide"
    rig = config["rig"]
    rig["parts"].remove("hammer")
    del rig["rest"]["hammer_face"], rig["attachments"]["hammer"]
    rig["rest"]["hand_R"] = [-5.88, 1.10, 11.2]
    config["posed_volume"]["origin_xyz"] = [-16, -7, -2]
    config["measurements"]["lowest_z"] = {}
    quality["items"] = {}
    quality.pop("loop_ground")
    front = ["S", "SW", "SE"]
    sides = front + ["W", "E"]
    quality["visibility"] = [
        {"label": label, "part": part, "materials": mats, "min_px": minimum, "directions": dirs}
        for label, part, mats, minimum, dirs in [
            ("eyes", "head", ["eye"], 2, front),
            ("trimmed beard", "head", ["beard"], 7, sides),
            ("work coat", "chest", ["coat"], 25, sides + ["NW", "N", "NE"]),
            ("sash", "pelvis", ["sash"], 4, sides),
        ]
    ]
    quality["loop_visibility"] = [
        {"feature": r["label"], "rows": r["directions"], "min_px": r["min_px"]}
        for r in quality["visibility"]
    ]
    quality["loop_visibility"][0]["stable_mask"] = True
    quality["loop_visibility"].append({"feature": "trimmed beard", "rows": ["S"],
                                       "min_px": 18, "stable_mask": True})
    quality["contacts"] = [[f"fore_{s}", f"hand_{s}"] for s in ("R", "L")]


def build(config):
    v = Volume(config)
    stocky_legs(v)
    chest = stocky_body(v, "coat")
    # A short, continuous coat hem exposes both trouser legs below the sash.
    ell(v, (0, -.09, 12.85), (4.60, 3.12, 2.24), "coat", "pelvis", 3.2)
    ell(v, (0, -.03, 13.37), (4.77, 3.23, .70), "sash", "pelvis", 3.3)
    v.paint(chest & (v.y > 1.5) & (v.z > 18.1 + .64*abs(v.x)), "linen", "chest")
    for side, sign in (("R", -1), ("L", 1)):
        bar(v, (sign*2.40, 1.02, 21.04), (-sign*.35, 2.93, 17.56),
            .53, "sash", "chest", .44)
        sleeve(v, side, "coat", "linen", 2.12, 1.65, .65)
    h = stocky_face(v)
    # Close-cropped sides follow the jaw; a level chin leaves the collar visible.
    ell(h, (0, 1.13, -1.88), (2.78, 2.16, 1.17), "beard", "head", 2.45)
    ell(h, (0, 2.01, -2.22), (1.68, 1.32, 1.16), "beard", "head")
    for sign in (-1, 1):
        bar(h, (sign*2.96, .84, -.43), (sign*2.16, 2.17, -2.02),
            .57, "beard", "head", .72)
        bar(h, (sign*.26, 2.95, -.87), (sign*1.67, 2.63, -1.23),
            .43, "lock", "head", .47)
    return v.material, v.part


if __name__ == "__main__":
    variant_cli(__file__, "tonbo", build, COLORS, configure=configure)
