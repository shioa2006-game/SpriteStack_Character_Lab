"""Independent world-to-pixel and rendered-silhouette checks at load-bearing and event markers."""
import math

import numpy as np

from exporters.guildward.profile import DIRECTIONS, ROOT, project
from research.verify_objects import centers, check
from spritestack.character import load_character


def world_xy(point, camera_index, heading, root=(0,0,0), gain=1):
    """Game placement in tiles/steps; round only after applying the camera to the world point."""
    x,y,z = point
    a = math.radians(-45*heading)
    wx = root[0] + (x*math.cos(a)-y*math.sin(a))/14
    wy = root[1] + (x*math.sin(a)+y*math.cos(a))/14
    wz = root[2] + gain*z/8
    t = math.radians(-45*(1+camera_index))
    return 16*math.sqrt(2)*np.array([wx*math.cos(t)+wy*math.sin(t),
                                    .5*(-wx*math.sin(t)+wy*math.cos(t))]) - [0,8*wz]


def nearest_alpha(clip, d, f, point):
    # Compare the original transparent sheet at its declared anchor, including near-side occlusion.
    im = clip.frame(d,f)
    coords = np.argwhere(np.asarray(im)[:,:,3] != 0)[:,::-1]
    target = np.asarray(clip.anchor)+project(point,d)
    return float(np.abs(coords+.5-target).max(axis=1).min())


def measure_actor(asset, clips, evidence):
    hands = {}
    rest = {}
    if asset != "wolf":
        model = load_character(ROOT/"characters"/asset/"character.json")
        for side in ("L","R"):
            feet = centers(model.source_grid,model.part_ids == model.parts["boot_"+side])
            xy = feet[feet[:,2] == feet[:,2].min(), :2]
            rest[side] = [*xy.mean(0), 0]
        required = {"rico":{"bow":"hand_L"}, "gard":{"hammer":"hand_R","shield":"hand_L"},
                    "tobi":{"bomb":"hand_R"}}[asset]
        for part,hand in required.items():
            attachment = evidence["idle"]["attachments"][part]
            check(attachment["hand"] == hand, asset+" "+part+" hand")
            side = 1 if hand == "hand_L" else -1
            p = centers(model.source_grid,model.part_ids == model.parts[part]).mean(0)
            check(side*p[0] > 0, asset+" rest equipment side")
            hands[part] = dict(hand=hand, center_xyz=p.tolist(), visible_px={
                d:evidence["idle"]["frames"][0][d]["visible_px"][part] for d in DIRECTIONS})
    else:
        rest = {n:p for n,p in evidence["idle"]["frames"][0]["points"].items()
                if n.startswith(("fore_", "hind_"))}
    contacts = {}
    for d,yaw in DIRECTIONS.items():
        # At k=0 world +x points to SE. Exercise all headings at nonzero world positions.
        drift = 0
        marker_alpha = []
        for foot,p in rest.items():
            marker_alpha.append(nearest_alpha(clips["idle"],d,0,p))
            for h in range(0,8,2):
                k = (list(DIRECTIONS).index(d)-1+h)%8
                for z in (0,1,2):
                    origin = (3,2,z)
                    screen = world_xy(p,k,h,origin)
                    left = np.rint(world_xy([0,0,0],k,h,origin)-clips["idle"].anchor)
                    sprite = left+clips["idle"].anchor+project(p,d)
                    drift = max(drift,float(abs(np.rint(screen)-np.rint(sprite)).max()))
        walking = []
        layout = clips["walk"].layout
        stance = layout["contact"]
        for side, frames in stance["inclusive_stance_cyclic"].items():
            for name in stance.get("diagonal_pairs",{}).get(side,[stance["sole_markers"][side]]):
                for f in frames:
                    point = evidence["walk"]["frames"][f]["points"][name]
                    walking.append(nearest_alpha(clips["walk"],d,f,point))
        check(drift <= 1 and max(marker_alpha) <= 1, f"{asset}/{d} sole / support {drift, marker_alpha}")
        contacts[d] = dict(stack_base_y=[0,-8],stack_tread_y=[-8,-16],
                           rounded_placement_error_px=int(drift), rest_sole_to_alpha_px=round(max(marker_alpha),3),
                           walk_marker_to_alpha_px=round(max(walking),3))
    return dict(rest_soles_xyz={k:list(v) for k,v in rest.items()},equipment=hands, directions=contacts)
