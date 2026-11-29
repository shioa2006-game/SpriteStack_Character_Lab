"""A crouched, articulated pile of split rock. Both materials use this same volume."""
import argparse
from pathlib import Path

import numpy as np

from characters.voxel_shapes import Volume
from monsters.biped import ROOT, feature, read, write

HERE = Path(__file__).parent
BANDS = ("joint","stone","slab","edge","socket","eyes","knuckle face")
REST = dict(pelvis=[0,-.65,11.7], chest=[0,-.55,20], neck=[0,1.5,24], head=[0,2.8,25.2],
            knuckle=[-12.7,5.5,7.3])
for side, s in (("R",-1),("L",1)):
    for name, point in dict(hip=[2.95,-.65,11.3], knee=[5.25,2.7,6.8], ankle=[3.85,-.65,2.1],
                            toe=[4.13,3.4,0], shoulder=[7.7,-.45,22.2],
                            elbow=[11.7,-1.9,15.1],hand=[12.4,2.65,7.65]).items():
        REST[name+"_"+side] = [s*point[0], *point[1:]]

def build(config):
    v = Volume(config)
    # Intersect sloping planes with a bevelled box. Each boulder has a different
    # fault plane and one broad exposed face, stable in the boulder's own space.
    def rock(center,radii,part,tone="stone",tilt=0,seed=0):
        x = (v.x-center[0])/radii[0]
        y = (v.y-center[1])/radii[1]
        z = (v.z-center[2])/radii[2] + tilt*x
        a = x+.13*y
        b = y-.10*x
        mask = ((np.abs(a)<1)&(np.abs(b)<1)&(np.abs(z)<1)&
                (np.abs(a)+.86*np.abs(b)+.95*np.abs(z)<2.02)&
                (.74*np.abs(a)+np.abs(z+.11*b)<1.43)&
                (.82*np.abs(b)+np.abs(a-.14*z)<1.49))
        v.paint(mask,tone,part)
        if tone!="joint":
            face=.62*z-.52*a+.34*b+.11*seed
            v.paint(mask & (face>.74),"slab",part)
            v.paint(mask & (face>1.02)&(b+.44*z>.49),"edge",part)

    rock([0,-.8,11.45],[5.15,3.70,3.0],"pelvis","joint")
    rock([0,.10,12.1],[4.93,3.6,2.45],"pelvis","stone",.17)
    rock([0,-.7,18.6],[7.4,4.3,5.35],"chest","joint")
    rock([0,-2.2,22.5],[7.5,3.75,3.85],"chest","stone",.08)
    rock([-.45,-4.47,20.5],[4.65,1.56,2.4],"chest","stone",-.17)
    rock([.38,-4.09,16.75],[3.65,1.63,1.62],"chest","stone",.18)
    rock([-.45,2.1,18.9],[6.25,3.25,3.55],"chest","stone",-.07)
    rock([.75,2.15,15.4],[4.15,2.20,1.62],"chest","slab",.17)
    for side,s in (("R",-1),("L",1)):
        def lump(x,y,z,r,part,color="stone",tilt=0,seed=0):
            rock([s*x,y,z],r,part+"_"+side,color,tilt*s,seed)
        lump(3.99,-.05,9.25,[2.72,2.66,3.31],"thigh","stone",-.2)
        lump(4.46,.65,5.08,[2.43,2.70,2.88],"shin","joint",.20)
        lump(5.08,1.38,5.99,[2.40,2.53,2.18],"shin","slab",.19)
        lump(3.97,.49,1.53,[2.64,3.21,1.95],"boot","stone",-.06)
        for i in (-1,0,1):
            lump(4.07+i*1.38,2.55-.36*abs(i),1.03,[.91,1.35,1.35],"boot","stone",.1*i)
        lump(9.55,-.8,19.3,[3.45,3.43,4.35],"upper","joint",-.19)
        lump(8.15,-.95,23.17,[4.79,4.30,4.72],"upper","stone",.44,side=="R")
        lump(10.99,-.46,20.75,[2.28,3.55,3.21],"upper","slab",.28)
        lump(11.75,-1.03,14.6,[2.82,2.95,3.15],"fore","joint",-.18)
        lump(12.03,.43,11.9,[3.24,3.39,4.41],"fore","stone",-.19)
        lump(12.48,2.42,7.64,[3.22,3.14,3.40],"hand","stone",.14)
        # The striking face is rock joined directly to the fist; it follows the wrist.
        knuckles = "knuckles" if side=="R" else "hand_L"
        for i in (-1,0,1):
            rock([s*(12.48+i*1.53),4.56-.32*abs(i),7.12+.13*i],
                 [1.1,1.51,2.08],knuckles,"stone",s*.12,i)
        lump(10.39,3.56,8.65,[1.42,1.73,1.55],"hand","slab",-.26)
        if side=="R":
            # The blow lands on the whole distal boulder. The wrist and thumb
            # stay with the palm; the knuckle shell wraps around its outer face.
            shell=(v.part==v.parts["hand_R"]) & ((v.z<9.1) | (v.x< -13.6) | (v.y>3.7))
            v.part[shell]=v.parts["knuckles"]
        front=(v.part==v.parts[knuckles]) & (v.y>4.92) & (v.z<8.70)
        v.material[front]=v.colors["knuckle face"]
    rock([0,2.63,24.8],[4.31,3.62,3.72],"head","joint")
    rock([0,4.96,23.51],[3.52,2.75,1.72],"head","stone")
    for s in (-1,1):
        v.paint(v.oval((s*1.75,6.85,25.40),(1.64,1.02,1.25)),"socket","head")
        v.paint(v.oval((s*1.77,7.53,25.41),(.86,.70,.87)),"eyes","head")
        rock([s*2.02,5.92,26.89],[2.35,2.23,.93],"head","slab",-.22*s)
    rock([-.12,3.44,27.54],[4.13,3.55,2.09],"head","stone",.11)
    return v.material,v.part

def generate(folder):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    out=p.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    c=read(ROOT/"monsters/goblin/character.json")
    colors=read(folder/"colors.json")
    palette=[dict(name=n,group=("rock" if n in ("stone","slab","edge","knuckle face") else n),
                  **dict(zip(("shadow","base","light"),colors[n]))) for n in BANDS]
    c["model"].update(shape_zyx=[64,44,72],origin_xyz=[-18,-10,0],palette=palette)
    rig=c["rig"]
    rig["parts"]=[n for n in rig["parts"] if n!="club"]+["knuckles"]
    rig.update(rest=REST,attachments={"knuckles":dict(hand="hand_R",marker="knuckle")})
    c["posed_volume"]=dict(origin_xyz=[-21,-15,-4],limit_xyz=[22,28,37],voxel_size=.5)
    c["walk"].pop("secondary")
    c["walk"].update(fps=7,head=dict(follow=[.42,.35,.45],snap=.5))
    c["walk"]["tuning"].update(stride_scale=.69,stance_start_y=1.9665,root_level_offset=1.25,
        knee_pole=[6,2,.1],root_bob_scale=2.4,root_sway_scale=2.05,twist_scale=.76,swing_lift_scale=1.10,torso_lean=2.8,
        arm_swing_scale={"R":-.90,"L":.90},hand_outward=.40,hand_lift=.65,wrist_pitch=0)
    c["breathe"].update(clip="../golem/settle.json",head_follow=0, lift_scale=1,lean_scale=1,lean_axis=[.25,1,0])
    c["attack"].update(clip="../golem/punch.json",cell=80,follow_cloth=False)
    c["attack"]["posed_volume"]=dict(origin_xyz=[-25,-17,-4],limit_xyz=[24,29,37],voxel_size=.5)
    c["attack"]["tuning"].update(weapon_axis=[0,1,0],step_side="L",head_snap=.5)
    v=[feature("fist","knuckles",["stone","slab","edge","knuckle face"],1,["S","SW","SE"]),
       feature("eyes","head",["eyes"],2,["S","SW","SE"])]
    c["measurements"]={"lowest_z":{},"visibility":{r["label"]:dict(part=r["part"],
           materials=[1+BANDS.index(m) for m in r["materials"]]) for r in v}}
    q=dict(version=1,cells=[64],model_builder="monsters.golem.build_model:build",
           published="../../docs/assets/"+folder.name,
           provenance=dict(palette="palette_provenance.json",samples="../golem/reference_palette.json"),
           items={"main":dict(part="knuckles",hand="hand_R",marker="knuckle")},visibility=v,
           loop_visibility=[dict(feature="eyes",rows=["S"],min_px=2,stable_mask=True)],
           walk=dict(arm_swing="contralateral",anchor_reference="support",visibility_min_px={"fist":1}),
           attack=dict(feature="fist",phase="impact",minimum_visible_px=15,path_materials=[1+BANDS.index("knuckle face")],
                       visibility=[dict(feature="fist",phases=["impact","follow through"],rows=["NW","NE"],min_px=18)]),
           motions={mode:dict(clip=c[mode]["clip"]) for mode in ("walk","attack","breathe")})
    write(out/"character.json",c)
    write(out/"quality.json",q)
    write(out/"palette_provenance.json",{"materials":{n:dict(source=("stone" if n=="knuckle face" else n),method="adjusted" if folder.name=="golem" else "derived",
          note="Reference rock planes; ice uses the same material slots.") for n in BANDS}})
    m,b=build(c)
    np.savez_compressed(out/"materials.npz",slices=m)
    np.savez_compressed(out/"part_ids.npz",parts=b)

if __name__=="__main__":
    generate(HERE)
