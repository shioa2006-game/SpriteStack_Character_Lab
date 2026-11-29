"""Skin a single wing fan between its moving arm, wrist, finger rays and flank."""
from pathlib import Path

import numpy as np

from monsters.biped import read
from spritestack.character import Grid
from spritestack.rig import rotate

HERE=Path(__file__).parent
RIG=read(HERE/"rig.json")
GRID=Grid.from_bounds(RIG["grid"])
NAMES=("body","head","wing_R","wing_L")
NEUTRAL=(0,0,0,0,0,0,0)
# Lift at the shoulder, bend at the wrist, backward sweep, pitch of the body,
# rise above the base altitude, forward displacement and jaw opening.
def pose(key):
    lift,bend,sweep,pitch,rise,forward,jaw=key
    tilt=rotate([1,0,0],pitch)
    root=np.array([0,forward,RIG["altitude"]+rise])
    def world(p):
        return root + tilt@p
    markers={"body":root, "nose":world(np.array([0,6.35,1.55]))}
    for label,sign in (("R",-1),("L",1)):
        ref=lambda n: np.array(RIG[n])*[sign,1,1]
        a,e,w,hip=map(ref,("shoulder","elbow","wrist","hip"))
        humerus=rotate([0,0,1],-sign*sweep*.45)@rotate([0,1,0],-sign*lift)
        forearm=humerus@rotate([0,0,1],-sign*sweep*.55)@rotate([0,1,0],-sign*bend*.32)
        ep=a+humerus@(e-a)
        wp=ep+forearm@(w-e)
        finger=forearm@rotate([0,1,0],-sign*bend*.68)
        for name,pt in (("shoulder",a),("elbow",ep),("wrist",wp),("hip",hip)):
            markers[name+"_"+label]=world(pt)
        for i,d in enumerate(RIG["digits"]):
            ray=np.array(d)*[sign,1,1]-w
            ridge=np.array([.23*sign,1.12,RIG["arch"][i]])
            markers[f"rib{i}_{label}"]=world(wp+finger@(.5*ray+ridge))
            markers[f"digit{i}_{label}"]=world(wp+finger@ray)
    return markers,tilt,jaw

class Skin:
    def __init__(self):
        self.m=np.zeros(GRID.shape,dtype=np.uint8)
        self.p=np.zeros_like(self.m)
        self.palette={n:i for i,n in enumerate(RIG["palette"],1)}
        self.owners={n:i for i,n in enumerate(NAMES,1)}

    def solid(self,low,high,test,color,part):
        lo=np.maximum(0,np.floor((low-GRID.origin)/GRID.spacing).astype(int))
        hi=np.minimum(GRID.size_xyz,np.ceil((high-GRID.origin)/GRID.spacing).astype(int)+1)
        box=tuple(slice(a,b) for a,b in zip(lo[::-1],hi[::-1]))
        xyz=(np.indices(self.m[box].shape).transpose(1,2,3,0)[...,::-1]+lo+.5)*GRID.spacing+GRID.origin
        mask=test(xyz)
        self.m[box][mask]=self.palette[color]
        self.p[box][mask]=self.owners[part]

    def rod(self,a,b,r,t,color,part):
        axis=b-a
        def inside(xyz):
            u=np.clip(((xyz-a)@axis)/(axis@axis),0,1)
            return np.sum((xyz-a-u[...,None]*axis)**2,axis=-1)<=(r+(t-r)*u)**2
        self.solid(np.minimum(a,b)-max(r,t),np.maximum(a,b)+max(r,t),inside,color,part)

    def triangle(self,a,b,c,thickness,color,part):
        ab,ac=b-a,c-a
        normal=np.cross(ab,ac)
        norm=np.linalg.norm(normal)
        if norm<.0001: return
        normal/=norm
        u=np.cross(ac,normal)/norm
        v=np.cross(normal,ab)/norm
        def inside(xyz):
            d=xyz-a
            i,j=d@u,d@v
            return (abs(d@normal)<thickness)&(i>=-.025)&(j>=-.025)&(i+j<=1.025)
        self.solid(np.minimum.reduce([a,b,c])-1.4,np.maximum.reduce([a,b,c])+1.4,inside,color,part)

def build(key=NEUTRAL):
    skeleton,tilt,jaw=pose(key)
    v=Skin()
    root=skeleton["body"]
    def pt(coords):return root+tilt@np.array(coords)
    def oval(center,r,color,part,slant=0,tip=0):
        center=np.array(center); r=np.array(r); w=pt(center)
        def inside(xyz):
            local=((xyz-w)@tilt)/r
            x,y,z=local.transpose(3,0,1,2)
            width=np.clip(1-tip*z,.16,1.4)
            return ((x-slant*z)/width)**2+(y/width)**2+z*z<=1
        extent=np.linalg.norm(r)*(1+abs(slant))
        v.solid(w-extent,w+extent,inside,color,part)
    for side,s in (("R",-1),("L",1)):
        wing="wing_"+side
        a,e,w,h=[skeleton[n+"_"+side] for n in ("shoulder","elbow","wrist","hip")]
        digits=[skeleton[f"digit{i}_{side}"] for i in range(4)]
        # Chord of each finger bows towards the leading edge. Adjacent membrane
        # panels share the exact curved spar and their trailing edge scallops inward.
        rails=[[w,skeleton[f"rib{i}_{side}"],end] for i,end in enumerate(digits)]
        rails.append([w,(w+h)*.5+tilt@np.array([.23*s,1.12,.42]),h])
        for i,(left,right) in enumerate(zip(rails,rails[1:])):
            mid=(left[1]+right[1])*.5+tilt@np.array([0,-.26,.35])
            hem=(left[2]+right[2])*.5
            hem+= (w-hem)/np.linalg.norm(w-hem)*RIG["scallop"][i]
            border=[w,left[1],left[2],hem,right[2],right[1]]
            for j,b in enumerate(border):
                v.triangle(mid,b,border[(j+1)%len(border)],.38,"web" if j==3 else "membrane",wing)
        for b,c in ((a,e),(e,w),(w,rails[-1][1]),(rails[-1][1],h),(h,a)):
            v.triangle((a+w+h)/3,b,c,.53,"web",wing)
        v.rod(a,e,.95,.74,"fur",wing)
        v.rod(e,w,.82,.68,"spar",wing)
        for i,(_,mid,end) in enumerate(rails[:-1]):
            v.rod(w,mid,.68 if i else .82,.53,"spar",wing)
            v.rod(mid,end,.56,.31,"spar",wing)
        v.rod(w,w+tilt@np.array([-.28*s,.42,.93]),.61,.24,"spar",wing)
    oval((0,-.25,-.2),(2.86,3.35,3.35),"fur","body")
    for s in (-1,1):
        v.rod(pt((s*1.1,-1.34,-1.72)),pt((s*1.63,-1.24,-3.5)),.62,.43,"spar","body")
        v.rod(pt((s*1.63,-1.24,-3.5)),pt((s*1.63,-.49,-4.0)),.46,.23,"muzzle","body")
    oval((0,2.40,1.48),(3.28,2.75,2.83),"fur","head")
    for s in (-1,1):
        oval((s*2.91,1.45,1.15),(1.05,1.46,1.31),"tuft","head",s*.63,.34)
        oval((s*2.38,1.81,4.92),(1.51,1.07,3.44),"tuft","head",s*.80,.51)
        oval((s*2.48,2.57,5.05),(1.0,.62,2.76),"ear","head",s*.82,.51)
        oval((s*1.76,4.37,2.0),(.92,.83,.90),"mouth","head")
        oval((s*1.79,4.98,2.12),(.67,.48,.65),"eyes","head")
    oval((0,4.36,.23-jaw*.65),(1.50,1.32,.67),"muzzle","head")
    oval((0,4.91,.63-jaw*.24),(1.47,.78,.51+jaw*.27),"mouth","head")
    oval((0,5.23,1.30),(1.50,1.18,.72),"muzzle","head")
    for s in (-1,1):
        v.rod(pt((s*1.0,5.65,.91)),pt((s*.91,5.64,.26)),.38,.21,"tooth","head")
    return v.m,v.p,skeleton

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    out=parser.parse_args().out
    out.mkdir(exist_ok=True,parents=True)
    material,parts,_=build()
    np.savez_compressed(out/"model.npz",slices=material,parts=parts)
