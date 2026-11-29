"""Tonbo sights along a raised iron fitting; his other hand carries a low short hammer."""
import numpy as np

from characters.guild_tailoring import bar, ell, legs, local_space, sleeve
from characters.voxel_shapes import Volume, model_cli


def apron(v):
    x,y,z=v.x,v.y,v.z
    ell(v,(0,-.10,12.46),(4.38,2.93,2.76),"pants","pelvis",2.5)
    chest=v.oval((0,-.12,16.96),(5.19,3.13,4.88),2.5)
    v.paint(chest,"linen","chest")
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


def smith_head(v):
    h=local_space(v,(0,.32,23.39),32,11)
    ell(h,(0,-.13,.42),(3.36,2.96,3.51),"skin","head",2.1)
    for sign in (-1,1):
        ell(h,(sign*3.10,-.05,-.02),(.61,.73,.92),"skin","head")
        ell(h,(sign*1.18,2.67,.51),(.65,.44,.52),"skin","head")
        ell(h,(sign*1.18+.18,3.05,.56),(.51,.42,.53),"eye","head",2.6)
        bar(h,(sign*.71,2.69,1.30),(sign*1.95,2.29,1.38),.36,"beard","head",.27)
    ell(h,(.12,2.91,-.09),(.90,.86,.73),"skin","head")
    # Broad cheeks taper to a forward-curling beard; tie and tuft remain proud in profile.
    ell(h,(0,1.25,-2.15),(3.31,2.51,2.50),"beard","head")
    for sign in (-1,1):
        bar(h,(sign*2.80,.48,-.25),(sign*2.63,1.67,-2.37),.81,"beard","head",1.07)
        bar(h,(sign*2.42,2.21,-1.79),(sign*.84,3.07,-4.21),1.00,"lock","head",.91)
        bar(h,(sign*.29,3.22,-.69),(sign*1.98,2.85,-1.42),.60,"beard","head",.81)
    bar(h,(0,2.60,-2.03),(.17,3.35,-4.86),1.61,"beard","head",.98)
    bar(h,(.17,3.35,-4.68),(.22,3.47,-5.23),1.04,"brass","head",.91)
    bar(h,(.22,3.47,-5.40),(.64,3.92,-6.91),.96,"beard","head",.58)


def tools(v):
    hand=v.joints["hand_R"]
    bar(v,hand+[.27,-.78,1.10],(-8.68,4.68,5.95),.60,"hide","hammer",.69)
    q=local_space(v,(-8.74,4.80,5.85),-23,9)
    head=q.oval((0,0,0),(2.43,1.29,1.33),5)
    q.paint(head,"iron","hammer")
    q.paint(head & (abs(q.x)>1.83),"edge","hammer")
    ell(v,hand,(1.22,1.26,1.24),"skin","hand_R",2.6)
    # The off-centre fingers grasp the lower-right rim, leaving the bore open.
    q=local_space(v,(9.90,2.68,27.54),6,-9)
    radius=np.hypot(q.x,q.z)
    rim=(radius>=1.50)&(radius<=2.55)&(abs(q.y)<.55)
    q.paint(rim,"iron","ring")
    q.paint(rim & ((radius<1.80)|((radius>2.10)&(q.z>.06))),"edge","ring")
    for angle in (30,150,250):
        a=np.radians(angle)
        ell(q,(1.93*np.cos(a),.40,1.93*np.sin(a)),(.45,.35,.45),"edge","ring")
    ell(v,v.joints["hand_L"],(1.19,1.03,1.10),"skin","hand_L",2.5)


def build(config):
    v=Volume(config)
    legs(v,"pants","pants","hide","welt",(2.10,1.63,1.34,1.04),(1.65,2.16),.58)
    apron(v)
    for side in ("R","L"):
        sleeve(v,side,"linen","linen",2.17,1.83,.21)
        el,hand=(v.joints[k+"_"+side] for k in ("elbow","hand"))
        bar(v,el+.68*(hand-el),el+.96*(hand-el),1.54,"hide","fore_"+side,1.26)
        bar(v,el+.73*(hand-el),el+.77*(hand-el),1.55,"welt","fore_"+side)
    smith_head(v)
    tools(v)
    return v.material,v.part


if __name__=="__main__":
    model_cli(build,__file__)
