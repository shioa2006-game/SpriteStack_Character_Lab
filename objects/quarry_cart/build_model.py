"""Generate quarry_cart from labelled half-unit slices."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    for side in (-1,1):
        for cy in (-4.1,4.1):
            r=np.hypot(y-cy,z-2.4)
            wheel=(abs(x-side*5)<.85)&(r<2.5)&(z>=0)
            v.paint(wheel,"iron","wheels")
            v.finish(wheel & (r<.9),"brass")
    tub=(abs(x)<4.1+.12*z)&(abs(y)<5.8+.12*z)&(z>=3)&(z<10.5)
    v.paint(tub,"oak","bed")
    v.finish(tub & ((z>9.4)|(abs(z-5)<.55)|(abs(abs(y)-4.3)<.55)),"iron")
    for cx,cy,h in ((-2,-2,3.2),(1.4,2,3.8),(2,-2.5,2.4),(-2.5,2.8,1.8)):
        ore=(abs(x-cx)*.95+abs(y-cy)*.73+abs(z-10)*1.05<h)&(z>=9)
        v.paint(ore,"slate","ore")
        v.finish(ore & (x>cx)&(z>10.6),"frost")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
