"""Generate guild_banner from labelled half-unit slices."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    rod=(abs(x)<8.5)&(y*y+(z-26.5)**2<1)
    v.paint(rod,"brass","rod")
    cloth=(abs(x)<6.5)&(abs(y-.5*np.sin(.85*x))<.8)&(z>=4+.55*abs(x))&(z<26.5)
    v.paint(cloth,"blue","cloth")
    v.finish(cloth & ((abs(x)>5.3)|(z<5.4+.55*abs(x))),"brass")
    v.finish(cloth & (abs(x)+.7*abs(z-19)<3.2),"frost")
    tie=(abs(abs(x)-4.3)<.8)&(abs(y)<1.1)&(z>=24.5)&(z<27.5)
    v.paint(tie,"honey","cloth")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
