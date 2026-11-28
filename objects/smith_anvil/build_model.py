"""Forged heel, waist and conical horn strapped to an end-grain stump."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    r=np.hypot(x+1,y)
    base=(r<5.6)&(z>=0)&(z<6.5)
    v.paint(base,"oak","stump")
    v.finish(base & (z<5.5) & (np.floor(np.arctan2(y,x+1)*4)%3==0),"walnut")
    v.finish(base & (z>4)&(z<5.3),"iron")
    v.box(-5.5,3.5,-3.25,3.25,6.5,8,"iron","body")
    width=1.65+abs(z-10.3)*.58
    v.paint((abs(x+1)<width*1.35)&(abs(y)<width*.74)&(z>=8)&(z<13),"iron","body")
    v.box(-8,3.5,-3.25,3.25,12,16,"steel","body")
    horn=(x>=3.5)&(x<11.5)&((y/3)**2+((z-14.3)/2)**2 < ((11.8-x)/8.3)**2)
    v.paint(horn,"steel","body")
    v.finish((z>=15.5)&(v.parts==v.owners["body"]),"edge")
    v.box(-6.5,-5,-1.5,0,15.5,16,"iron","body")
    return v


if __name__ == "__main__":
    model_cli(__file__,build)
