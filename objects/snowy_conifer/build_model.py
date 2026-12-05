"""Generate snowy_conifer from labelled half-unit slices."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    v.paint((x*x+y*y<4.8)&(z>=0)&(z<28),"oak","trunk")
    theta=np.arctan2(y,x)
    for base,h,r in ((6,15,10.5),(14,15,8.3),(22,14,6.3),(29,13,4.6)):
        t=(z-base)/h
        flutes=1+.10*np.cos(7*theta+.24*base)+.045*np.sin(3*theta)
        crown=(t>=0)&(t<1)&(np.hypot(x,y)<r*flutes*(1-t))
        v.paint(crown,"pine","needles")
        v.finish(crown & (t>.15+.11*np.cos(5*theta)),"snow")
        v.finish(crown & (t>.2)&(x<-.4)&(np.cos(5*theta)>.38),"frost")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
