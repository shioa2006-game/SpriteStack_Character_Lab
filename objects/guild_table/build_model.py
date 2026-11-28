"""Round tavern table with three plank colours, exposed aprons and four feet."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    for cx in (-4.2,4.2):
        for cy in (-3.4,3.4):
            # Splayed legs leave the negative space under the apron open.
            splay=(11-z)*.07
            leg=(abs(x-cx-np.sign(cx)*splay)<1)&(abs(y-cy-np.sign(cy)*splay)<1)&(z>=0)&(z<11)
            v.paint(leg,"oak","legs")
            v.finish(leg & (z<1.5),"walnut")
    v.box(-5,5,-4.3,4.3,9,11,"walnut","legs")
    disc=(x/8.5)**2+(y/7.5)**2<1
    v.paint(disc & (z>=10.5) & (z<13),"oak","top")
    v.finish(disc & (z>=12) & (np.floor((y+8)/3)%2==0),"honey")
    v.finish(disc & (z>=10.5)&(z<11.5),"walnut")
    # A glazed tankard and a shallow plate leave the edge clear for elbows.
    v.paint(((x+3)**2+(y-1)**2<1.65**2)&(z>=13)&(z<16),"turquoise","setting")
    v.paint(((x+3)**2+(y-1)**2<.95**2)&(z>=15.5)&(z<16),"walnut","setting")
    v.paint(((x-2.5)**2+(y+1)**2<2.1**2)&(z>=13)&(z<13.8),"vellum","setting")
    return v


if __name__ == "__main__":
    model_cli(__file__,build)
