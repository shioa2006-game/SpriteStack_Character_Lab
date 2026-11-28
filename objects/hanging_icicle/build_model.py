import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    shelf=(abs(x)<6.8)&(abs(y)<2.9)&(abs(x)+abs(y)<8.3)&(z>=24)&(z<26.5)
    v.paint(shelf,"azure","lip")
    v.finish(shelf & (z>25.5),"snow")
    neck=(y>=-7)&(y<0)&(abs(x)<3.2-.16*y)&(z>=24)&(z<25.5)
    v.paint(neck,"ice","lip")
    v.finish(neck & (z>25),"snow")
    for cx,cy,length,r in [(-4.8,.2,7,1.8),(-1.5,-.2,12,2.3),(2.2,.3,8.5,1.8),(5,-.4,5.5,1.4)]:
        t=(z-24+length)/length
        spike=(t>0)&(t<=1)&(abs(x-cx)+.85*abs(y-cy)<r*t+.25)
        v.paint(spike,"ice","teeth")
        v.finish(spike & (x<cx)&(y>=cy),"snow")
        v.finish(spike & (x>cx+.3)&(y<cy),"azure")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
