"""Mimoza holds a sheaf to her left ribs and offers one loose commission."""
import numpy as np

from characters.guild_tailoring import bar, ell, legs, paper_plane, sleeve
from characters.voxel_shapes import Volume, model_cli


def dress(v):
    x,y,z = v.x,v.y,v.z
    angle = np.arctan2(x, y)
    flare = np.clip((13.6-z)/10,0,1)
    fold = np.cos(8*angle+.3)
    radius = np.hypot(x/(2.8+2.7*flare), (y+.12)/(2.0+1.55*flare))*(1+.035*fold)
    hem = 3.55 + .28*fold + .20*np.cos(angle)
    skirt = (z>hem) & (z<13.7) & (radius<1) & ((radius>.71)|(z>11.3))
    v.paint(skirt,"leaf","pelvis")
    v.paint(skirt & (abs(z-hem-.68)<.30),"hem","pelvis")
    # Curved over-panel follows the volume of the dress, with a scalloped lower seam.
    bottom = 5.0+.45*abs(angle)+.20*np.cos(9*angle)
    apron = (abs(angle)<1.06) & (z>bottom) & (z<14) & (radius<1.13) & (radius>.81)
    v.paint(apron,"cream","pelvis")
    v.paint(apron & (abs(z-bottom-.68)<.24),"seam","pelvis")
    v.paint(apron & (abs(x-1.42)<1.18) & (z>8) & (z<10.4) & ((z>9.85)|(abs(x-1.42)>.90)),"seam","pelvis")
    torso = v.oval((0,0,16.55),(3.03,2.1,4.45),2.3) & (z>12.8)
    v.paint(torso,"leaf","chest")
    bib = (abs(x)<1.55+.11*(z-14)) & (y>1.05)
    v.paint(torso & bib,"cream","chest")
    ell(v,(0,-.04,13.1),(3.04,2.29,.85),"pine","pelvis",3)
    # Crossed apron ties and bow appear above the wide green back.
    for sign in (-1,1):
        bar(v,(sign*1.83,-1.1,19.68),(-sign*1.8,-1.84,13.45),.41,"cream","chest")
        ell(v,(sign*.97,-2.25,13.1),(1.04,.57,.67),"pine","pelvis")
        bar(v,(0,-2.25,13.0),(sign*1.62,-2.82,10.0),.48,"pine","pelvis",.38)
    ell(v,(0,.1,20.05),(2.1,1.85,1.0),"cream","chest")
    ell(v,(0,1.81,19.88),(.76,.6,.65),"pine","chest")


def bob_and_glasses(v):
    x,y,z = v.x,v.y,v.z
    ell(v,(0,.25,23.85),(3.03,2.54,3.18),"skin","head",2.2)
    bob = v.oval((0,-.32,24.28),(3.64,2.98,3.78),2.3)
    fringe = 25.31+.35*x+.32*np.cos(x*1.5)
    v.paint(bob & ((y<.72) | (z>fringe) | ((abs(x)>2.53)&(y<1.83))),"honey","head")
    for offset in (-1.6,.10,1.53):
        v.path([(offset,-2.29,26.58),(offset+.69,-.92,27.72),
                (offset+.46,.85,27.38),(offset-.64,2.13,25.56)],.42,"straw","head")
        bar(v,(offset,-2.39,26.42),(offset-.59,-2.64,22.58),.57,"straw","head",.32)
    for sign in (-1,1):
        bar(v,(sign*2.6,.97,25.83),(sign*3.13,1.12,22.37),.87,"straw","head",.73)
        bar(v,(sign*3.13,1.12,22.37),(sign*2.72,1.78,20.98),.79,"honey","head",.48)
    # Clear lenses. The metal only occupies the annulus and bridge.
    for sign in (-1,1):
        cx=1.39*sign
        ell(v,(cx,2.53,24.10),(.97,.67,.97),"skin","head",2.6)
        ell(v,(cx,3.0,24.16),(.46,.39,.60),"eye","head",2.7)
        radial=np.hypot((x-cx)/1.23,(z-24.10)/1.23)
        depth=3.23-.14*abs(x)
        rim=(radial<=1.18)&(radial>=.83)&(abs(y-depth)<.35)
        v.paint(rim,"wire","head")
        bar(v,(sign*2.49,2.91,24.19),(sign*3.16,.88,24.32),.30,"wire","head")
    bar(v,(-.36,3.02,24.32),(.36,3.02,24.32),.30,"wire","head")
    ell(v,(0,2.78,23.48),(.48,.52,.46),"skin","head")
    smile=v.oval((.13,2.75,22.33),(1.04,.52,.60))
    v.paint(smile & (z<22.64+.14*x),"smile","head")
    pin=np.array([-3.34,1.17,25.65])
    ell(v,pin+[-.39,-.55,.31],(.85,.72,.79),"pine","head")
    bar(v,pin,pin+[-.83,-1.53,-2.48],.67,"pine","head",.46)
    bar(v,pin,pin+[-.73,-.54,-3.25],.55,"pine","head",.34)
    for angle in np.arange(5)*2*np.pi/5:
        offset=np.array([.48*np.cos(angle),.55*np.cos(angle),.82*np.sin(angle)])
        ell(v,pin+[-.31,.26,.05]+offset,(.58,.55,.59),"petal","head")
    ell(v,pin+[-.56,.54,.01],(.43,.43,.45),"straw","head")


def requests(v):
    # Upright staggered leaves with visible warm page edges in the left arm.
    for i in range(3):
        u,h,d=paper_plane(v,(4.55+.25*i,2.15+.38*i,18.74-.24*i),
                          (1,-.28,.10+.10*i),(.05+.055*i,0,1))
        page=(abs(u)<1.82)&(abs(h)<3.15)&(abs(d)<.35)
        v.paint(page,"ink","bundle")
        v.paint(page & (abs(u)<1.51)&(abs(h)<2.85),"parchment","bundle")
        v.paint(page & (abs(u)<1.08)&(abs(h-.8)<.24),"ink","bundle")
    u,h,d=paper_plane(v,(-8.68,6.59,18.74),(1,.24,.25),(.1,-.78,.63))
    sheet=(abs(u)<3.12)&(abs(h)<2.27)&(abs(d-.026*u*u)<.43)
    v.paint(sheet,"parchment","sheet")
    v.paint(sheet & ((h< -1.88)|(u< -2.78)),"seam","sheet")
    v.paint(sheet & (abs(u+.22)<1.56)&(abs(h-.45)<.26),"ink","sheet")
    for side in ("R","L"):
        ell(v,v.joints["hand_"+side],(.89,.89,.80),"skin","hand_"+side,2.6)


def build(config):
    v=Volume(config)
    legs(v,"cream","cream","shoe","seam",(1.12,.92,.89,.67),(1.11,1.62),.16)
    dress(v)
    for side in ("R","L"):
        sleeve(v,side,"leaf","cream",1.47,1.01,.23)
    bob_and_glasses(v)
    requests(v)
    return v.material,v.part


if __name__ == "__main__":
    model_cli(build,__file__)
