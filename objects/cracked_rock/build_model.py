"""Generate cracked_rock from labelled half-unit slices."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    for part,h0,height,width in (("base",0,16,8.5),("crown",12,12,6.1)):
        t=(z-h0)/height
        r=np.maximum(0,1-.52*t-.32*t**4)
        solid=(t>=0)&(t<1)&((abs(x+.9*t)/width)**2.7+(abs(y-.6*t)/(width*.86))**2.7<r**2.7)
        # Keep the lower state intact where the two tiers overlap.
        solid &= v.parts==0
        v.paint(solid,"mauve",part)
        fissure=.75+1.6*np.sin(z*.64)+.14*z
        v.finish(solid & (((abs(x-fissure)<.8)&(y>0))|((abs(y+.23*z-1.3*np.sin(z*.67))<.6)&(x<0))),"joint")
        v.finish(solid & (abs(x-fissure-1.1)<.48)&(y>0),"wear")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
