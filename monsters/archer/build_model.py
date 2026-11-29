"""Skeleton Guard's unarmoured bones with a lowered, recurved left-hand bow."""
import numpy as np

from characters.skeleton_guard.build_model import SHAPE, build as skeleton
from characters.voxel_shapes import Volume
from monsters.biped import ROOT, feature, generate, read

# Local to the grip; the outward cant separates both limbs from the ulna in rear views.
BOW = np.array([(5.18,-4.25,-8.25),(2.72,-2.25,-7.36),(.88,.18,-5.40),
                (.11,.43,-2.15),(0,0,0),(-.28,.68,2.81),(-.50,1.06,5.34),
                (.15,-.10,7.88),(2.85,-3.90,10.12)])

def configure(c, q):
    model,rig = c["model"],c["rig"]
    model["shape_zyx"] = SHAPE
    model["palette"] = model["palette"][:11] + [dict(name=n,group=g) for n,g in
                                                [("yew","bow"),("sinew","string")]]
    rig["parts"] = rig["parts"][:-2] + ["bow"]
    rest = rig["rest"]
    del rest["sword_tip"], rest["shield_center"]
    rest.update(elbow_R=[-5.65,.45,17.90],hand_R=[-2.1,2.90,15.30],
                elbow_L=[6.44,-.60,17.68],hand_L=[6.42,2.30,14.37])
    tips = (BOW[[0,-1]] + rest["hand_L"]).round(4).tolist()
    rest["bow_tip"] = tips[1]
    rig["attachments"] = {"bow":{"hand":"hand_L","marker":"bow_tip"}}
    walk = c["walk"]
    del walk["fine"]
    walk["fps"] = 9
    walk["tuning"].update(stance_start_y=2.5365,arm_swing_scale={"R":-.87,"L":.46},
                          hand_lift={"R":.46,"L":.35},wrist_pitch={"R":0,"L":0},swing_lift_scale=1.38,
                          root_level_offset=-.02,root_bob_scale=1.55)
    walk["head"] = dict(follow=[.45,.34,.80],snap=.5)
    attack = read(ROOT/"characters/rico/character.json")["attack"]
    attack.update(clip="shoot.json",posed_volume=dict(origin_xyz=[-24,-18,-3],limit_xyz=[26,32,45],voxel_size=.5))
    attack["tuning"]["weapon_axis"] = BOW[-1].tolist()
    idx = {m["name"]:i for i,m in enumerate(model["palette"],1)}
    attack["bow"].update(tips=tips,length=14.2,string_material=idx["sinew"],
                         shaft_material=idx["yew"],feather_material=idx["rag"],point_material=idx["bronze"])
    c["attack"] = attack
    c["measurements"] = {"lowest_z":{"bow floor":[idx["yew"],idx["sinew"]]}}
    q["items"] = {"off":{"part":"bow","hand":"hand_L","marker":"bow_tip"}}
    q["continuous"] = [{"part":"bow","through":["hand_L"]}]
    q["visibility"] = [feature("bow","bow",["yew","sinew"],4),
                       feature("ribs","chest",["rib"],4),
                       feature("eyes","head",["eyes"],1,["S"])]
    q["loop_visibility"] = [dict(feature="eyes",rows=["S"],min_px=2,stable_mask=True)]
    q["walk"] = dict(arm_swing="contralateral",visibility_min_px={"bow":4,"ribs":4},
                     lowest_z_at_least={"bow floor":1})
    q["attack"] = dict(feature="bow",phase="loose", minimum_visible_px=8,
                       path_materials=[idx["yew"]],planted_feet=True,
                       transient_visibility=[dict(part="arrow",phase="aim",min_px=2)])

def build(config):
    v = Volume(config)
    v.material,v.part = skeleton(config,armed=False)
    grip = v.joints["hand_L"]
    points = grip+BOW
    v.path(points,.73,"yew","bow")
    for lower, upper in ((1,2),(6,7)):
        start = points[lower]
        span = points[upper]-start
        v.paint(v.rod(start+.22*span,start+.48*span,.76),"bronze","bow")
    v.paint(v.rod(points[0],points[-1],.53),"sinew","bow")
    v.paint(v.rod(points[3],grip+[0,.14,1.21],.84),"hide","bow")
    v.paint(v.oval(grip,(.90,.95,1.03),2.5),"bone","hand_L")
    return v.material,v.part

if __name__ == "__main__":
    generate(__file__, "skeleton_guard", build, configure)
