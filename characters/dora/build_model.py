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
    v.paint(torso & (y>.7)&(abs(x)<.44+.40*np.maximum(z-20,0)),"linen","chest")
    # High collar wraps continuously behind the neck, low in the open front.
    collar=v.oval((0,-.15,23.88),(3.69,2.43,2.01),2.85)
    wings = (y < -.26) | ((abs(x) > 2.33+.34*(z-23)) & (y < 1.48))
    v.paint(collar & wings,"binding","chest")
    v.paint(collar & wings & (z>23.72) & (y<.58),"coat","chest")
    ell(v,(0,.30,24.09),(1.49,1.55,1.63),"skin","chest")
    for side in (-1,1):
        bar(v,(side*1.50,.96,24.18),(side*.68,2.12,22.28),.61,"linen","chest",.39)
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
    h=local_space(v,(0,.18,27.38),-4,8)
    x,y,z=h.x,h.y,h.z
    ell(h,(0,.2,.1),(3.20,2.64,3.28),"skin","head",2.25)
    ell(h,(0,2.74,-.12),(.58,.64,.72),"skin","head")
    ell(h,(1.36,2.65,.64),(.86,.48,.56),"linen","head")
    ell(h,(1.27,2.96,.62),(.55,.47,.59),"eye","head",2.6)
    bar(h,(.73,2.65,1.51),(1.99,2.31,1.82),.35,"brow","head",.27)
    bar(h,(-.76,2.74,-1.35),(.48,2.88,-1.43),.36,"smile","head",.37)
    bar(h,(.48,2.88,-1.43),(1.19,2.59,-1.09),.37,"smile","head",.29)
    hair=h.oval((0,-.49,1.12),(3.36,2.95,3.02),2.2)
    swept = (z > 2.38+.34*x) | (y < -.15) | ((x < -2.62) & (y < 1.55))
    h.paint(hair & swept,"copper","head")
    for start,mid,end in [
        ((-1.93,1.92,2.21),(-2.96,-.43,2.76),(-2.72,-2.53,.02)),
        ((-.52,1.53,3.44),(-1.14,-.39,4.07),(-1.67,-3.10,1.52)),
        ((1.17,1.34,3.14),(1.21,-.25,3.82),(.32,-3.30,1.35)),
        ((2.39,.21,2.28),(2.54,-1.58,2.21),(1.61,-3.20,-.12))]:
        bar(h,start,mid,.67,"glint","head",.72)
        bar(h,mid,end,.72,"copper","head",.40)
    for sign in (-1,1):
        ell(h,(sign*2.83,.12,-.72),(.53,.65,.77),"skin","head")
        ell(h,(sign*2.96,.30,-1.58),(.47,.41,.64),"gold","head")
    # Side part above the bare left ear; the long right lock curves round the cheek.
    h.path([(1.92,.85,3.05),(.48,2.10,2.86),(-1.38,2.41,2.20),
            (-2.72,1.89,1.38)],.63,"glint","head")
    bar(h,(-2.70,1.76,1.54),(-3.51,1.64,-.36),.86,"copper","head",.82)
    bar(h,(-3.51,1.64,-.36),(-2.78,2.02,-2.13),.82,"copper","head",.45)
    bar(h,(-3.20,1.84,.94),(-3.65,1.96,-.23),.43,"glint","head",.31)
    # The band meets the upper corners of the pad and disappears into the hair.
    h.path([(-.82,2.84,1.27),(-.24,2.74,1.92),(.65,2.76,2.60),
            (1.75,2.12,3.34),(2.53,.70,3.38),(2.56,-.85,1.95)],.30,"strap","head")
    h.path([(-1.87,2.69,1.18),(-2.72,2.92,1.07),(-3.48,2.23,.96),
            (-3.64,1.53,.84),(-3.54,1.18,.52),(-3.30,.94,.66),
            (-3.24,.95,1.23)],.39,"strap","head")

    # The pad curves around the socket, with a broad top and a tapered lower edge.
    u, rise = x + 1.15, z - .48
    width = 1.18 + .13 * np.clip(rise, -1, 1)
    seat = 2.68 + .24*u
    pad = (abs(u/width)**2.3 + abs(rise/1.26)**2.3 + abs((y-seat)/.65)**2.3 <= 1)
    h.paint(pad, "patch", "head")


def order_book(v):
    u,h,d=paper_plane(v,(5.88,2.64,19.55),(.84,.55,-.18),(.21,-.13,1))
    case=(abs(u)<2.30)&(abs(h)<4.33)&(abs(d)<1.35)
    boards=case & ((abs(d)>.72)|(u<-1.62))
    v.paint(boards,"ledger","ledger")
    block=(abs(d)<=.73)&(u>=-1.66)&(u<2.23)&(abs(h)<4.14)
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
