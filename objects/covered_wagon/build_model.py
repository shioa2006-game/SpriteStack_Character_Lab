import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    b=v.box
    b(-4.75,4.75,-8.5,8,6,8.5,"oak","bed")
    for side in (-1,1):
        cx=side*4.75
        b(cx-.65,cx+.65,-8.5,8,8,11.5,"trim","bed")
        # Shafts, saddle straps and a lighter front board show the hitch end.
        b(side*3-.5,side*3+.5,6,14,5,6.5,"oak","bed")
        for cy in (-5,5):
            r=np.hypot(y-cy,z-4.25)
            wheel=(abs(x-side*6)<.8)&(r<4.4)&((r>3.2)|(abs(y-cy)<.48)|(abs(z-4.25)<.5))
            v.paint(wheel,"beam","wheels")
            v.finish(wheel & (r>4),"iron")
            v.paint((abs(x-side*6)<1.25)&(r<1.2),"trim","wheels")
    b(-5,5,-8.5,-7.5,8,11.5,"oak","bed")
    b(-4.75,4.75,5,7,11,12.5,"beam","bed")
    roof=14+8*np.sqrt(np.maximum(0,1-(x/5.8)**2))
    for cy in (-7.5,0,6):
        arch=(abs(x)<5.8)&(abs(y-cy)<.55)&(z>=roof-1.5)&(z<=roof)
        v.paint(arch,"oak","hoops")
        for side in (-1,1):
            b(side*5-.5,side*5+.5,cy-.5,cy+.5,10,17,"oak","hoops")
    cover=(abs(x)<5.8)&(y>=-8)&(y<6.5)&(z>=roof-.25)&(z<roof+1)
    v.paint(cover,"linen","canvas")
    v.finish(cover & ((abs(y+6)<.85)|(abs(y-4.5)<.85)|(abs(y+.75)<.65)),"cloth")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
