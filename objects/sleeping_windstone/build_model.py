"""Generate sleeping_windstone from labelled half-unit slices."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    plinth=(abs(x)<7)&(abs(y)<5)&(abs(x)+abs(y)<10)&(z>=0)&(z<3)
    v.paint(plinth,"ash","plinth")
    body=((x/6.2)**2+(y/4.1)**2+((z-8.4)/7.8)**2<1)&(z>=2)
    v.paint(body,"sage","idol")
    v.finish(body & (abs(z-9.3-.22*x-1.2*np.cos(x*.73))<.65)&(y>1.5),"joint")
    v.finish(body & (z<5)&((x+.7*y)%4<1.5),"moss")
    v.finish(plinth & (z>2)&(y>1),"moss")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
