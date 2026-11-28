import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    b=v.box
    b(-6,6,-4,4,0,3,"violet","stand")
    b(-4.75,4.75,-3.25,3,3,5,"stone","stand")
    b(-1.5,1.5,-2.5,0,5,26,"violet","stand")
    b(-8.5,8.5,-2,2,25,27,"violet","stand")
    b(-8,8,-2.25,2.25,27,28,"stone","stand")
    for cx,h in [(-6,8),(-2.1,12),(2,10),(6,7)]:
        b(cx-.4,cx+.4,.75,1.6,22.5,25,"beam","pipes")
        pipe=(abs(x-cx)<1.15)&(abs(y-1.25)<1)&(z>=23-h)&(z<23)
        v.paint(pipe,"ice","pipes")
        v.finish(pipe & ((abs(z-21)<.5)|(z<24-h)),"violet")
        skin=(abs(x-cx)<1.5)&(abs(y-1.25)<1.4)&~pipe&(z>=23-h)&(z<23)
        v.paint(skin,"gold","resonance")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
