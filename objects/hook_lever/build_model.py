import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    b=v.box
    chamfer=(abs(x)<6)&(abs(y)<4.5)&(abs(x)+abs(y)<9)&(z>=0)&(z<4)
    v.paint(chamfer,"violet","plinth")
    v.finish(chamfer&(z>=3),"stone")
    for cy in (-2.3,2.3):
        b(-2,2,cy-.65,cy+.65,4,7.5,"iron","plinth")
    v.paint((x*x+(z-7)**2<1.6**2)&(abs(y)<3.5),"trim","plinth")
    b(-.75,.75,-.8,.8,7.5,18,"beam","arm")
    knob=(x*x+y*y+(z-18)**2<2.15**2)
    v.paint(knob,"rust","arm")
    v.finish(knob&(z>19),"clay")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
