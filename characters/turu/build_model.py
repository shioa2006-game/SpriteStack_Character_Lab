"""Tsuru receives travellers in a tied kerchief, indigo wrap and linen apron."""
from characters.guild_tailoring import bar, ell, legs, sleeve
from characters.resident_tailoring import face, jacket, long_skirt
from characters.voxel_shapes import Volume, model_cli


def dress_and_kerchief(v):
    legs(v,"coat","coat","boots","leather",(1.22,1.03,.91,.72),(1.19,1.64),.19)
    angle, radius = long_skirt(v,12.2,3.90,(3.10,2.04),(4.05,2.72),"coat","collar")
    apron = (abs(angle)<1.08) & (radius>.78) & (radius<1.14)
    apron &= (v.z>4.64+.48*abs(angle)) & (v.z<12.75)
    v.paint(apron,"apron","pelvis")
    shirt = jacket(v,12.37,18.48,(3.07,3.29),2.14,"coat")
    v.paint(shirt & (v.z < 12.38),"coat","pelvis")
    bib = shirt & (v.y>1.52) & (abs(v.x)<1.64+.05*(v.z-15)) & (v.z>12.37) & (v.z<16.87)
    v.paint(bib,"apron","chest")
    for sign in (-1,1):
        bar(v,(sign*1.68,.85,19.30),(-sign*.32,2.13,16.97),.51,"collar","chest")
    ell(v,(0,-.07,12.33),(3.22,2.30,.63),"tie","pelvis",3.1)
    for sign in (-1,1):
        ell(v,(sign*.83,-2.37,12.38),(.92,.48,.57),"apron","pelvis")
        bar(v,(sign*.28,-2.31,12.13),(sign*1.34,-2.63,10.24),.40,"tie","pelvis")
    for side in ("R","L"):
        sleeve(v,side,"coat","collar",1.51,1.03,.50)
    h = face(v,(3.17,2.52,3.02),9,1.29,.71,elderly=True)
    cap = h.oval((0,-.18,.46),(3.42,2.90,3.36),2.2)
    edge = 1.21 + .34*h.y - .12*h.x
    h.paint(cap & (h.z>edge),"scarf","head")
    h.paint(cap & (h.z>edge) & (h.z<edge+.49),"selvedge","head")
    for sign in (-1,1):
        bar(h,(sign*2.48,1.57,1.69),(sign*3.00,.98,-1.13),.70,"hair","head")
    ell(h,(.70,-2.47,-.27),(1.95,1.48,1.63),"hair","head")
    ell(h,(1.03,-3.37,.29),(1.07,1.00,.87),"selvedge","head")
    for tip in ((2.91,-3.35,-1.77),(.31,-3.78,-2.65)):
        bar(h,(1.05,-3.34,.17),tip,.63,"scarf","head",.43)
    return h


def build(config):
    v = Volume(config)
    dress_and_kerchief(v)
    return v.material, v.part


if __name__ == "__main__":
    model_cli(build, __file__)
