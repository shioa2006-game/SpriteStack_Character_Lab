"""Generate rock_rubble from labelled half-unit slices."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    for part,bottom in (("course",0),("upper",8)):
        for cx,cy,sx,sy,h in ((0,0,4.8,4.6,8),(-5,1,3.5,3.2,5.5),(4.5,2,3.3,3.8,5),
                              (-2,-4,4.2,3.5,6),(3,-4.8,3.6,2.6,4),(-3,5,2.4,2.3,3)):
            if bottom and cx:
                sx,sy=sx*.78,sy*.8
            t=(z-bottom)/h
            u,w=(x-cx)/sx,(y-cy)/sy
            solid=(t>=0)&(t<1)&(np.maximum(abs(u),abs(w))+.2*abs(u+w)<1.23-.12*t)
            v.paint(solid,"ash" if cx<=0 else "mauve",part)
            v.finish(solid & (z>bottom+h-1)&(x<cx-.8),"wear")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
