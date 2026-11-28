import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    b=v.box
    b(-7,7,-7,7,0,3,"stone","tower")
    width=7.2-z*.095
    tower=(abs(x)<width)&(abs(y)<width)&(z>=3)&(z<38)
    v.paint(tower,"oak","tower")
    edge_x=abs(x)>width-1.4
    edge_y=abs(y)>width-1.4
    bands=(abs(z-12)<.75)|(abs(z-23)<.75)
    v.finish(tower & ((edge_x & edge_y)|((edge_x | edge_y) & bands)),"beam")
    window=(abs(x)<1.5)&(y>0)&(z>13)&(z<18)
    v.finish(tower & window,"beam")
    roofline=47-1.6*np.maximum(abs(x),abs(y))
    cap=(abs(x)<6)&(abs(y)<6)&(z>=36)&(z<roofline)
    v.paint(cap,"beam","tower")
    v.finish(cap & (z>roofline-1.3),"snow")
    v.finish(tower & edge_y & (abs(z-7-.8*x)<.7),"beam")
    hub=(x*x+(z-36)**2<2.4**2)&(y>=2.5)&(y<8)
    v.paint(hub,"iron","tower")
    # Four radial spars with cloth on just one side. +Y shaft points toward the viewer.
    for k in range(4):
        a=k*np.pi/2
        radial=x*np.cos(a)-(z-36)*np.sin(a)
        across=x*np.sin(a)+(z-36)*np.cos(a)
        spar=(radial>=0)&(radial<19)&(abs(across)<.8)&(y>=7.5)&(y<9)
        v.paint(spar,"beam","sails")
        web=(radial>5)&(radial<18.5)&(across>=.45)&(across<1.6+(radial-4)*.33)
        sail=web&(y>=8)&(y<9)
        v.paint(sail,"cloth","sails")
        v.finish(sail & ((radial>16.5)|(abs(radial-10)<.5)),"trim")
        bright=sail&(y>=8.5)&(radial<16.5)&(abs(radial-10)>=.5)
        # Removable outer linen face also covers the back when fully spread.
        edge=((y>=7.5)&(y<8))|((y>=9)&(y<9.5))
        v.paint(edge & web & (radial<16.5)&(across>1)&(abs(radial-10)>=.5),"linen","full_linen")
        if k==0:
            v.finish(bright & (radial<8),"rust")
    v.paint((x*x+(z-36)**2<2.1**2)&(y>=9)&(y<10.5),"rust","sails")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
