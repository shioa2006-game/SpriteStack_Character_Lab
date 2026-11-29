"""A bristled boar with a removable coat of solid ice. +Y points down the charge lane."""
from pathlib import Path

import numpy as np

from monsters.biped import read
from monsters.lake_shapes import Skin
from monsters.turtle.build_model import space
from spritestack.rig import rotate

HERE = Path(__file__).parent
SPEC = read(HERE / "model.json")
RIG = SPEC["rig"]


def blade(v, start, end, width_axis, width, depth, face, edge, part, crest=None):
    """Convex pointed scale with an offset keel, a bevel and a darker underside."""
    start, end = np.array(start), np.array(end)
    axis = end - start
    length = np.linalg.norm(axis)
    axis = axis / length
    across = np.array(width_axis, dtype=float)
    across -= axis * (axis @ across)
    across /= np.linalg.norm(across)
    normal = np.cross(axis, across)
    if normal[2] < 0:
        normal *= -1
    delta = (v.x-start[0], v.y-start[1], v.z-start[2])
    def project(vector):
        return sum(c * d for c, d in zip(vector, delta))
    t = project(axis) / length
    span = width * np.minimum(1, np.minimum((t+.16)*2.7, (1.08-t)*1.25))
    u = project(across) / np.maximum(span, .01)
    h = project(normal)
    bevel = depth * (1-.62*np.abs(u)) * np.clip((1.12-t)*1.65, .14, 1)
    mask = (t>=0) & (t<=1) & (abs(u)<=1) & (h>=-bevel*.66) & (h<=bevel)
    v.paint(mask, edge, part)
    v.paint(mask & (h>-.30*bevel), face, part)
    if crest:
        v.paint(mask & (abs(u)<.19) & (h>.48*bevel) & (t>.18), crest, part)


def trunk(v):
    v.oval((0,-6.4,-.75),(6.35,7.3,6.3),"chestnut","rump")
    v.oval((0,-1,.4),(6.7,9.0,6.8),"chestnut","rump")
    v.oval((0,4.3,.45),(7.5,6.5,8.55),"umber","shoulders",lean=-.14)
    v.oval((0,5.1,2.25),(6.9,6.4,7.5),"bristle","mane",lean=-.27)
    # A dark saddle narrows over the loin. Its sawtooth border follows the larger locks.
    occupied = (v.parts==v.owners["rump"]) | (v.parts==v.owners["mane"])
    saddle = v.z > 4.25 + .28*abs(v.x) + .6*np.cos(v.y*1.4)
    v.paint(occupied & saddle,"mane","mane")
    for side in (-1,1):
        for i in range(4):
            y = 7.2-3.8*i
            z = 5.0-.64*i
            x = side*(4.6-.18*i)
            blade(v,(x,y,z),(x+side*2.15,y-5.35,z-2.45),(side*.3,0,1),
                  2.15,1.3,"gold_fur","umber","mane")
            blade(v,(side*5.9,y,1.8-i*.27),(side*(7.1-i*.24),y-3.9,-2.1-i*.32),
                  (0,1,-.5),1.75,.97,"bristle","umber","mane")
        for i in range(4):
            y=6.8-i*3.2
            z=8.1-i*.95
            v.segment([side*1.55,y,z-.95],[side*(2.3+.18*i),y-4.4,z+1.6],
                      1.85,.26,"mane" if i%2==0 else "bristle","mane",width=1.35,depth=.92)
    v.ribbon([[0,-11,.4,1.55],[.75,-14,.45,1.32],[2.0,-16,1.45,1.12],
              [3.0,-16.6,3.1,.87],[3.2,-15.65,4.25,.29]],"bristle","tail")


def mantle(v):
    # Bridge the withers to the forehead; the tusks and muzzle stay uncovered.
    blade(v,(0,6.3,8.4),(0,11.2,1.6),(1,0,0),4.5,2.05,
          "glacier","ice_edge","shoulder_ice","frost")
    # Back-to-front shingling leaves the tips standing free of the next row.
    for i in reversed(range(4)):
        y=7.5-i*4.0
        z=8.45-i*.95
        blade(v,(0,y,z-1.4),(0,y-5.8,z+3.25),(1,0,0),
              3.75,1.76,"frost","ice_edge","shoulder_ice","ridge")
    for s in (-1,1):
        for i in reversed(range(4)):
            y=7.55-i*4.0
            z=6.2-i*.85
            x=s*(3.5-.15*i)
            blade(v,(x,y,z),(s*(7.1-.23*i),y-5.15,z+1.7),(s*.9,0,-.65),
                  2.95,1.7,"frost","ice_edge","shoulder_ice","ridge")
            blade(v,(s*(5.25-.19*i),y,z-.85),(s*(9.35-.38*i),y-3.65,z-2.8),
                  (0,1,-.3),2.9,1.52,"glacier","ice_edge","flank_ice","frost")
            blade(v,(s*(5.9-.2*i),y+.65,z-3.0),(s*(8.25-.28*i),y-2.85,z-7.3),
                  (0,1,-.38),2.5,1.28,"frost","ice_edge","flank_ice")


def head(v):
    v.oval((0,1,-.42),(5.1,5.65,4.57),"bristle","skull",lean=-.32)
    v.oval((0,4.1,-1.4),(3.92,4.0,2.7),"gold_fur","skull",lean=-.3)
    v.oval((0,5.5,-1.05),(3.6,3.9,2.48),"umber","skull",lean=-.45)
    v.oval((0,8.85,-1.87),(3.42,1.85,2.24),"nose","snout",lean=-.08)
    for side,s in (("L",1),("R",-1)):
        v.oval((s*1.43,10.24,-1.53),(.87,.81,1.04),"nostril","snout")
        v.segment([s*3.4,-.9,1.85],[s*5.65,-1.85,7.15],1.7,.22,"mane","skull",depth=1.14)
        v.segment([s*3.76,.05,2.61],[s*5.17,-1.18,6.26],.97,.22,"ear","skull")
        v.oval((s*3.67,4.18,.79),(1.20,1.18,.98),"nostril","skull")
        v.oval((s*3.99,4.57,.86),(.74,.91,.68),"amber","eyes")
        v.segment([s*2.25,4.73,1.57],[s*4.31,2.1,2.67],.85,.84,"mane","skull")
        v.segment([s*3.7,1.1,-.5],[s*5.05,-.65,-3.1],1.67,.32,"gold_fur","skull")
        v.ribbon([[s*2.95,6.25,-2.65,1.44],[s*5.12,6.65,-2.51,1.48],
                  [s*7.25,7.65,-1.12,1.28],[s*8.12,7.95,1.3,.93],
                  [s*7.82,7.65,4.35,.29]],"ivory","tusk_"+side)


def brow(v):
    blade(v,(0,-2.35,4.35),(0,7.05,1.12),(1,0,0),4.72,1.85,"frost","ice_edge","brow_ice","ridge")
    for s in (-1,1):
        blade(v,(s*1.3,.05,3.75),(s*5,1.6,2.17),(0,1,0),
              1.95,1.09,"glacier","ice_edge","brow_ice")


def legs(v, body, origin, key):
    joints={}
    for fore in (True,False):
        region="fore" if fore else "hind"
        for label,s in (("L",1),("R",-1)):
            part=region+"_"+label
            mirror=np.array([s,1,1])
            socket=body @ (np.array(RIG[region+"_socket"])*mirror-[0,0,14]) + origin
            sole=np.array(RIG[region+"_sole"],dtype=float)*mirror
            sole[1]+=s*(.55 if fore else -.42)
            spread=key.get("spread",0)
            sole += [s*spread*(1.0 if fore else .24),key.get(region+"_step",0),0]
            sole[2]+=key.get(region+"_lift",0)
            if "gait" in key:
                phase=(key["gait"]+(0 if fore==(label=="L") else 3))%6
                stride=RIG["sprint_step"] if key.get("run") else RIG["walk_step"]
                sole[1]+=(1.5,.5,-.5,-1.5,-.9,.9)[phase]*stride*key.get("gait_scale",1)
                sole[2]+=(0,0,0,0,1.8,1.5)[phase]*(1.6 if key.get("run") else 1)
            ankle=sole+[0,-.45,2.3]
            knee=.56*socket+.44*ankle + [s*.42,-1.2 if fore else 2.0,.15]
            hock=.25*socket+.75*ankle+[s*.20,-.9 if fore else -1.65,.05]
            v.segment(socket,knee,3.05 if fore else 2.85,2.14,"bristle" if fore else "chestnut",part)
            v.segment(knee,hock,2.15,1.47,"gold_fur",part)
            v.segment(hock,ankle,1.47,1.44,"umber",part)
            for toe in (-1,1):
                v.oval(sole+[toe*.81,.38,1.06],(.98,1.79,1.26),"hoof",part,lean=-.23)
            joints[part+"_sole"]=sole
    return joints


def pose(key, armored):
    v=Skin(SPEC)
    body=rotate([0,1,0],key.get("roll",0)) @ rotate([1,0,0],key.get("pitch",0))
    origin=np.array([key.get("sway",0),key.get("surge",0),14+key.get("sink",0)])
    center=origin+body @ (np.array(RIG["head"])-[0,0,14]+[0,key.get("reach",0),key.get("breath",0)])
    neck=body @ rotate([0,0,1],key.get("yaw",0)) @ rotate([1,0,0],key.get("nod",0))
    torso=space(v,body,origin,[-12,-18,-10],[12,13,13])
    face=space(v,neck,center,[-9,-5,-5],[9,12,8])
    joints=legs(v,body,origin,key)
    trunk(torso)
    head(face)
    if armored:
        mantle(torso)
        brow(face)
    joints.update(nose=center+neck@[0,10.5,-1.85],shoulder=origin+body@[0,4,7],
                  tusk_L=center+neck@[7.82,7.65,4.35],tusk_R=center+neck@[-7.82,7.65,4.35])
    return v,{k:p.tolist() for k,p in joints.items()}
