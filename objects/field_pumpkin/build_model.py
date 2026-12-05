"""Generate field_pumpkin from labelled half-unit slices."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    theta=np.arctan2(y,x)
    lobes=1+.13*np.cos(theta*9)
    fruit=((np.hypot(x,y)/(6.6*lobes))**2+((z-4.3)/4.7)**2<1)&(z>=0)
    v.paint(fruit,"gourd","fruit")
    v.finish(fruit & (np.cos(9*theta)<-.55),"russet")
    stalk=((x-.18*(z-8))**2+y*y<1.4)&(z>=8)&(z<11.5)
    leaf=((x-2.5)**2/6+(y+.8)**2/2<1)&(abs(z-8.5+.19*x)<.65)
    v.paint(stalk|leaf,"moss","stalk")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
