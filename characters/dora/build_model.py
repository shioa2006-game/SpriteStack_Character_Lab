"""Dora with swept copper hair, a split riding coat and a brass-cornered ledger."""
import numpy as np

from characters.guild_tailoring import bar, ell, legs, local_space, paper_plane, sleeve
from characters.voxel_shapes import Volume, model_cli


def riding_coat(v):
    x,y,z=v.x,v.y,v.z
    angle=np.arctan2(x,y)
    drop=np.clip(15.3-z,0,10)
    edge=.37+.035*drop
    radius=np.hypot(x/(3.28+.20*drop),(y+.13)/(2.24+.14*drop))
    hem=4.65+1.75*np.cos(angle)+.63*np.cos(3*angle)
    skirt=(abs(angle)>edge)&(z>hem)&(z<15.6)&(radius<1.03)&(radius>.73)
    # A vent separates two coattails from the back, too.
    skirt &= (abs(angle)<3.02)|(z>10.5)
    v.paint(skirt,"coat","pelvis")
    v.paint(skirt & ((z-hem<.69)|(abs(angle)<edge+.14)),"binding","pelvis")
    ell(v,(0,-.1,14.7),(3.05,2.24,2.15),"coat","pelvis")
    torso=v.oval((0,-.16,19.55),(3.83,2.46,4.96),2.25) & (z>15.05)
    v.paint(torso,"coat","chest")
    v.paint(torso & (y>.7)&(abs(x)<.34+.26*np.maximum(z-20,0)),"linen","chest")
    # High collar wraps continuously behind the neck, low in the open front.
    collar=v.oval((0,-.15,23.88),(3.69,2.43,2.01),2.85)
    v.paint(collar & ((y<.66)|(abs(x)>1.77+.36*(z-23))),"binding","chest")
    v.paint(collar & (z>23.65)&((y<.52)|(abs(x)>2.18+.32*(z-23))),"coat","chest")
    for side in (-1,1):
        bar(v,(side*2.6,1.36,23.75),(side*.77,2.08,20.53),.49,"binding","chest",.32)
    for z0 in (18.35,20.0):
        bar(v,(-1.22,2.04,z0),(1.17,2.03,z0+.12),.35,"binding","chest")
        ell(v,(1.02,2.24,z0+.12),(.42,.36,.38),"gold","chest")
    ell(v,(0,0,15.60),(3.52,2.57,1.75),"red","pelvis",3.4)
    tail=v.rod((1.75,1.95,15.45),(3.26,2.63,9.16),.97,.90)
    v.paint(tail,"red","pelvis")
    v.paint(tail & (z<9.66),"gold","pelvis")
    ell(v,(0,.06,14.04),(3.50,2.57,.48),"boot","pelvis",3)
    ell(v,(.5,2.41,14.06),(.85,.37,.52),"gold","pelvis",3)
    ell(v,(-2.88,.51,12.18),(1.28,1.45,1.47),"binding","pelvis",3)


def head(v):
    # A slight lift exposes her chin between the two collar points.
    h=local_space(v,(0,.12,27.10),-4,7)
    x,y,z=h.x,h.y,h.z
    ell(h,(0,.2,.1),(2.96,2.55,3.20),"skin","head",2.2)
    ell(h,(0,2.53,-.12),(.58,.60,.72),"skin","head")
    ell(h,(1.18,2.72,.61),(.61,.54,.72),"eye","head",2.6)
    bar(h,(.68,2.47,1.33),(1.81,2.16,1.49),.31,"copper","head")
    bar(h,(.18,2.54,-1.24),(1.02,2.32,-1.04),.25,"binding","head")
    hair=h.oval((0,-.49,1.12),(3.36,2.95,3.02),2.2)
    h.paint(hair & ((z>1.91+.18*x)|(y<.10)|(abs(x)>2.53)&(y<1.46)),"copper","head")
    for start,mid,end in [
        ((-1.93,1.92,2.21),(-2.96,-.43,2.76),(-2.72,-2.53,.02)),
        ((-.52,1.53,3.44),(-1.14,-.39,4.07),(-1.67,-3.10,1.52)),
        ((1.17,1.34,3.14),(1.21,-.25,3.82),(.32,-3.30,1.35)),
        ((2.39,.21,2.28),(2.54,-1.58,2.21),(1.61,-3.20,-.12))]:
        bar(h,start,mid,.67,"glint","head",.72)
        bar(h,mid,end,.72,"copper","head",.40)
    # Diagonal strap crosses the brow and returns under the copper hair at the nape.
    h.path([(-2.79,.78,-.18),(-1.4,2.30,.61),(-.41,2.72,1.00),
            (1.65,2.03,2.20),(2.53,.70,2.32),(2.56,-.85,1.83)],.34,"patch","head")
    ell(h,(-1.25,2.43,.52),(1.17,.54,1.06),"patch","head",2.45)
    for sign in (-1,1):
        ell(h,(sign*2.83,.12,-.72),(.53,.65,.77),"skin","head")
        ell(h,(sign*2.96,.30,-1.58),(.47,.41,.64),"gold","head")


def order_book(v):
    u,h,d=paper_plane(v,(5.74,2.54,19.55),(.85,-.52,-.17),(.26,.10,1))
    case=(abs(u)<2.30)&(abs(h)<4.33)&(abs(d)<1.11)
    boards=case & ((abs(d)>.54)|(u<-1.55))
    v.paint(boards,"ledger","ledger")
    block=(abs(d)<=.65)&(u>=-1.6)&(u<2.10)&(abs(h)<4.05)
    v.paint(block,"pages","ledger")
    corners=case & (abs(u)>1.41)&(abs(h)>3.24)
    bands=case & (u< -1.53)&((abs(h-2.27)<.35)|(abs(h+2.16)<.35))
    v.paint((corners | bands) & boards,"gold","ledger")
    stamp=case & (d>.50)&(abs(abs(u)*1.25+abs(h-.45)-1.0)<.28)
    v.paint(stamp,"gold","ledger")
    ell(v,v.joints["hand_L"],(1.08,1.19,1.04),"skin","hand_L",2.65)


def build(config):
    v=Volume(config)
    legs(v,"boot","binding","boot","binding",(1.57,1.30,1.18,.86),(1.34,1.93),.85)
    for side in ("L","R"):
        ell(v,v.joints["knee_"+side],(1.34,1.38,1.48),"boot","thigh_"+side)
    riding_coat(v)
    for side in ("R","L"):
        sleeve(v,side,"coat","linen",1.62,1.14,.38)
        sh,el,hand=(v.joints[k+"_"+side] for k in ("shoulder","elbow","hand"))
        bar(v,sh,sh+.42*(el-sh),1.70,"binding","upper_"+side,1.61)
        bar(v,sh,sh+.28*(el-sh),1.74,"coat","upper_"+side,1.64)
        bar(v,el+.65*(hand-el),el+.94*(hand-el),1.02,"boot","fore_"+side,.90)
    head(v)
    hand=v.joints["hand_R"]
    bar(v,hand,hand+[1.20,.48,-.17],.67,"skin","hand_R",.47)
    order_book(v)
    return v.material,v.part


if __name__=="__main__":
    model_cli(build,__file__)
