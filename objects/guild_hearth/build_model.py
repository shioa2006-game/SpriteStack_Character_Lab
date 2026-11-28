"""Block-built arch with a recessed firebox, crossed split logs and removable fire."""
import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x,y,z = v.x,v.y,v.z
    b = v.box
    b(-11,11,-5,7,0,2,"ash","masonry")
    b(-10,10,-5,-2.5,2,22,"char","masonry")
    # Mortar sits behind the face. The gap under the voussoirs stays open.
    opening = (abs(x)<5.8) & ((z<10) | (x*x+(z-10)**2<5.8**2))
    face = (abs(x)<10) & (y>=-3) & (y<4) & (z>=2) & (z<22) & ~opening
    v.paint(face,"ash","masonry")
    for row in range(5):
        base=2+row*4
        for col in range(-2,3):
            start=col*7+(row%2)*3.5
            block=face & (x>=start+.4) & (x<start+7) & (z>=base+.45) & (z<base+4) & (y>2.5)
            v.finish(block,("stone","lightstone","stone")[(row+col)%3])
    arch=(z>=9.5)&(y>=4)&(y<5)&(x*x+(z-9.5)**2>=5.7**2)&(x*x+(z-9.5)**2<8.5**2)
    sector=np.floor(np.arctan2(z-9.5,x)*7/np.pi)
    v.paint(arch,"stone","masonry")
    v.finish(arch & (sector%2==1),"lightstone")
    b(-11,11,-5,5.5,21,23,"walnut","mantel")
    b(-11.5,11.5,-5.5,6,23,25,"honey","mantel")
    taper=(abs(x)<8-(z-25)*.22)&(abs(y+1)<3.5)&(z>=25)&(z<33)
    v.paint(taper,"stone","masonry")
    b(-7,7,-5,3,32.5,34,"lightstone","masonry")
    for slant in (-.37,.45):
        log=(abs(x)<5)&((y-2-slant*x)**2+(z-3.5)**2<1.6**2)
        v.paint(log,"walnut","fuel")
        v.finish(log & (abs(x)>4.1),"honey")
    for cx,cy,h,tilt in [(-2,1,6,-.14),(0,.8,10,.16),(2.4,1.6,5,.2)]:
        dz=z-4
        flame=(dz>=0)&(dz<h)&((x-cx-tilt*dz)**2+(y-cy)**2 < (2.2*(1-dz/h))**2)
        v.paint(flame,"ember","flame")
        v.finish(flame & (dz<3.8) & (abs(x-cx)<1.25),"goldfire")
    return v


if __name__ == "__main__":
    model_cli(__file__,build)
