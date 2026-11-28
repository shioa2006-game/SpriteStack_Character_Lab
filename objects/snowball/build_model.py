import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v=Joinery(spec)
    x,y,z=v.x,v.y,v.z
    dz=z-9.5
    radius=np.sqrt(x*x+y*y+dz*dz)
    # Nested growth rings share their centre, veins and contact orientation.
    for name,r in (("outer",9.5),("middle",7.5),("core",5)):
        body=radius<r
        mound=body & (dz>=0)&(dz<8)
        v.paint(body,"snow",name)
        v.paint(mound,"snow",name+"_mound")
        v.finish(body & (dz<-.26*r+.18*x+.1*y),"frost")
        seam=abs(dz-.33*x+.15*y+np.cos(y*.5)*.7-r*.15)<.65
        v.finish(body & (seam | ((y<-.35*r)&(x>.35*r)&(dz>0))),"frost")
        v.finish(body & ((seam & (x<-.2*r))|(dz<-.68*r+.18*x)),"ice")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
