import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    # Crooked trunk, spreading roots, then two forks that reach into the crown.
    cx=.105*z-1.4
    trunk=(np.hypot(x-cx,y+.6)<3.2-.052*z+2.3*np.exp(-z/2))&(z>=0)&(z<25)
    v.paint(trunk,"oak","trunk")
    v.finish(trunk & (abs(x-cx+.65+.4*np.sin(z*.38))<.65),"beam")
    for dx,dy,h in [(-.51,-.2,25),(.45,.25,26),(-.2,.48,22)]:
        t=np.maximum(z-12,0)
        limb=((x-dx*t)**2+(y-dy*t)**2<(2.15-.075*t)**2)&(z>=12)&(z<h)
        v.paint(limb,"oak","trunk")
    for i,(cx,cy,cz,rx,ry,rz) in enumerate([
        (-6,-3,23,6.5,5.5,5),(4,-4,25,7,6,7),(-8,3,27,5.5,5,5),
        (7,3,26,6.5,6,5.5),(-2,0,31,7,6.5,6),(2.5,.5,35,5,5,5)]):
        d=((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2
        lobe=d<1+.09*np.cos(x*.69+y*.4)*np.cos(z*.77)
        v.paint(lobe,("pine","leaf","leaf","pine","leaf","moss")[i],"crown")
        v.finish(lobe & (z>cz+rz*.47)&(np.sin(.5*x-.4*y)+np.cos(.6*z)>.75),"moss")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
