"""Tonbo pauses by his anvil, his bound beard over the apron and hammer at his thigh."""
import numpy as np

from characters.guild_tailoring import bar, ell, legs, local_space, sleeve
from characters.voxel_shapes import Volume, model_cli


def stocky_legs(v):
    legs(v,"pants","pants","hide","welt",(2.10,1.63,1.34,1.04),(1.65,2.16),.58)


def stocky_body(v, shirt):
    ell(v,(0,-.10,12.46),(4.38,2.93,2.76),"pants","pelvis",2.5)
    chest=v.oval((0,-.12,16.96),(5.19,3.13,4.88),2.5)
    v.paint(chest,shirt,"chest")
    return chest


def apron(v):
    x,y,z=v.x,v.y,v.z
    stocky_body(v, "linen")
    # A bent leather slab follows the belly round to his flanks.
    front=3.10-.063*x*x-.034*(z-16.55)**2
    width=3.73+.13*(19.5-z)
    bib=(z>12.04)&(z<20.33-.09*abs(x))&(abs(x)<width)&(abs(y-front)<.56)
    v.paint(bib,"apron","chest")
    v.paint(bib & ((z>19.69)|(abs(x)>width-.41)),"welt","chest")
    for sign in (-1,1):
        v.path([(sign*2.65,2.24,19.37),(sign*3.46,.31,21.22),(sign*3.37,-1.51,20.68),
                (sign*1.42,-2.72,16.84),(-sign*2.84,-2.62,12.8)],.60,"hide","chest")
        ell(v,(sign*2.74,2.44,19.77),(.53,.45,.48),"brass","chest")
    # Single crossed hammer brand, kept clear of the beard tip.
    for sign in (-1,1):
        bar(v,(sign*1.08,3.50,17.37),(-sign*.96,3.55,15.58),.27,"welt","chest")
        bar(v,(sign*.71,3.55,17.62),(sign*1.48,3.49,16.9),.33,"brass","chest")
    width=4.09+.14*(13-z)
    lower=(abs(x)<width)&(z>5.18+.13*abs(x))&(z<13.36)&(abs(y-(2.98-.052*x*x+.053*(12-z)))<.63)
    v.paint(lower,"apron","pelvis")
    v.paint(lower & ((z<6.02+.13*abs(x))|(abs(x)>width-.38)),"welt","pelvis")
    ell(v,(0,.06,12.60),(4.65,3.22,.85),"hide","pelvis",3.4)
    ell(v,(.45,3.08,12.63),(1.02,.40,.65),"brass","pelvis",3.2)
    ell(v,(-3.72,1.55,10.88),(1.5,1.25,1.74),"hide","pelvis",3)
    for xo in (-3.94,-3.12):
        bar(v,(xo,2.43,10.6),(xo-.19,2.59,13.5),.35,"iron","pelvis",.42)


def stocky_face(v):
    h = local_space(v, (0, .32, 23.75), 0, -3)
    ell(h, (0, -.10, .38), (3.47, 2.98, 3.57), "skin", "head", 2.15)
    for sign in (-1, 1):
        ell(h, (sign*3.18, -.02, -.04), (.61, .74, .92), "skin", "head")
        ell(h, (sign*1.48, 2.65, 1.02), (.98, .59, .68), "linen", "head")
        ell(h, (sign*1.31, 3.08, 1.00), (.58, .46, .62), "eye", "head", 2.5)
        bar(h, (sign*.80, 2.72, 2.01), (sign*2.12, 2.30, 2.23),
            .46, "lock", "head", .38)
    ell(h, (0, 2.98, -.10), (.95, 1.02, .80), "skin", "head")
    return h


def smith_head(v):
    h = stocky_face(v)

    # Wide cheek fans converge into a single bound tail ahead of the leather bib.
    ell(h, (0, 1.35, -2.29), (3.67, 2.49, 2.70), "beard", "head")
    for sign in (-1, 1):
        bar(h, (sign*3.01, .55, -.12), (sign*3.13, 1.90, -2.60),
            .85, "beard", "head", 1.04)
        bar(h, (sign*2.95, 1.92, -2.55), (sign*1.25, 3.16, -5.44),
            1.04, "beard", "head", .95)
        bar(h, (sign*2.38, 2.93, -2.08), (sign*.92, 3.65, -5.68),
            .81, "lock", "head", .59)
        bar(h, (sign*.36, 3.46, -1.23), (sign*2.09, 3.05, -1.87),
            .66, "lock", "head", .69)
    bar(h, (0, 2.9, -2.48), (0, 3.85, -6.27), 1.74, "beard", "head", 1.08)
    bar(h, (0, 3.86, -6.18), (.06, 4.00, -6.90), 1.15, "brass", "head", 1.0)
    bar(h, (.08, 4.02, -7.13), (.38, 4.36, -8.50), .95, "beard", "head", .49)


def lowered_hammer(v):
    hand = v.joints["hand_R"]
    head_center = hand + [-.98, 1.12, -5.37]
    bar(v, hand + [.24, -.32, 1.06], head_center, .61, "hide", "hammer", .69)
    q = local_space(v, head_center, -17, 7)
    head = q.oval((0, 0, 0), (2.43, 1.29, 1.33), 5)
    q.paint(head, "iron", "hammer")
    q.paint(head & (abs(q.x) > 1.83), "edge", "hammer")
    ell(v, hand, (1.21, 1.24, 1.20), "skin", "hand_R", 2.6)
    palm = v.joints["hand_L"]
    ell(v, palm, (1.02, 1.02, 1.31), "skin", "hand_L", 2.45)


def build(config):
    v=Volume(config)
    stocky_legs(v)
    apron(v)
    for side in ("R","L"):
        sleeve(v,side,"linen","linen",2.17,1.83,.21)
        el,hand=(v.joints[k+"_"+side] for k in ("elbow","hand"))
        bar(v,el+.68*(hand-el),el+.96*(hand-el),1.54,"hide","fore_"+side,1.26)
        bar(v,el+.73*(hand-el),el+.77*(hand-el),1.55,"welt","fore_"+side)
    smith_head(v)
    lowered_hammer(v)
    return v.material,v.part


if __name__=="__main__":
    model_cli(build,__file__)
