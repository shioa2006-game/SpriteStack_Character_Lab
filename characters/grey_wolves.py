"""Prepare an adventurer's humanoid rig for an unarmed escort."""
import json
from pathlib import Path


def escort(config, quality, *, source, retained, cloth, elbow, hand, fps, stride, swing, eyes, garment):
    del config["attack"], quality["attack"], quality["motions"]["attack"]
    rig = config["rig"]
    for part, attachment in rig["attachments"].items():
        rig["parts"].remove(part)
        del rig["rest"][attachment["marker"]]
    rig["attachments"] = {}
    for side, sign in (("R", -1), ("L", 1)):
        for joint, (x, y, z) in (("elbow", elbow), ("hand", hand)):
            rig["rest"][joint+"_"+side] = [sign*x, y, z]
    palette = config["model"]["palette"]
    palette[:] = [m for m in palette if m["name"] in retained]
    palette.extend({"name": name, "group": group} for name, group in cloth)
    config["measurements"]["lowest_z"] = {}
    config["breathe"].update(head_follow=.06, lift_scale=.83, lean_scale=2.25)
    walk = config["walk"]
    walk["fps"] = fps
    # Three forward advances per step. Start each support foot half a step ahead.
    clip = json.loads((Path(source).parent / walk["clip"]).read_bytes())
    walk["tuning"].update(stride_scale=stride, stance_start_y=1.5*clip["forward_each_frame"]*stride,
                          arm_swing_scale={"R": -swing, "L": swing})
    quality.update(items={}, continuous=[], visibility=[], loop_visibility=[],
                   contacts=[["hand_R", "fore_R"], ["hand_L", "fore_L"]])
    garment_name, owner, swatches, visible = garment
    features = [(eye, "head", [eye], ["S"], pixels) for eye, pixels in eyes.items()]
    features.append((garment_name, owner, swatches, list(config["view"]["directions"]), visible))
    for label, part, materials, directions, minimum in features:
        quality["visibility"].append(dict(label=label, part=part, materials=materials,
                                          directions=directions, min_px=minimum))
        quality["loop_visibility"].append(dict(feature=label, rows=directions, min_px=minimum,
                                              stable_mask=label in eyes))
    quality["walk"] = {
        "arm_swing": "contralateral", "max_center_drift_px": 3,
        "head": {"features": list(eyes)},
        "visibility_min_px": {garment_name: visible},
    }
