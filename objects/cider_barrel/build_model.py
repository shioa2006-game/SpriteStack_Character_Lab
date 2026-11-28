"""Swelled cider staves, forged hoops, inset plank head and a bung."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    radius=np.hypot(x,y)
    profile=5.4+1.35*np.sin(np.pi*z/16)
    cask=(radius<profile)&(z>=0)&(z<16)
    v.paint(cask,"oak","staves")
    angle=np.arctan2(y,x)
    stave=np.floor((angle+np.pi)*12/(2*np.pi))
    v.finish(cask & (stave%3==1),"honey")
    v.finish(cask & (stave%3==2),"walnut")
    for level in (2.5,11.75):
        hoop=(radius<profile+.45)&(z>=level)&(z<level+1.75)
        v.paint(hoop,"iron","hoops")
        v.finish(hoop & (x<-.5)&(z<level+.65),"steel")
    v.paint((radius<5.6)&(z>=15.5)&(z<16.25),"walnut","head")
    lid=(radius<4.85)&(z>=16)&(z<16.5)
    v.paint(lid,"honey","head")
    v.finish(lid & (abs((x+5)%3-.25)<.28),"oak")
    v.paint(((x+2)**2+(y-.7)**2<.95**2)&(z>=16.5)&(z<17),"walnut","head")
    return v


if __name__ == "__main__":
    model_cli(__file__,build)
