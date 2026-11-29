"""Continuous water body, hooked crest and an S-shaped trailing stream."""
import numpy as np

from monsters.lake_shapes import Skin


def build(spec, key):
    rise, surge, trail, curl, ripple, jet = key
    skin = Skin(spec)
    altitude = spec["altitude"]["body_center_z"]
    cz = altitude+rise
    cy = surge
    def knot(x,y,z,r):
        return [x,y+cy,z+cz,r]
    tail = [knot(0,-.25,-2,3), knot(-.85,-1.3,-5,2.4),
            knot(-1.8+curl*.25,-1.7-trail*.18,-7.8,1.8),
            knot(1.3+curl*.45,-2.6-trail*.52,-9.3+ripple*.25,1.45),
            knot(4.65+curl*.8,-3.7-trail*.8,-10+ripple*.65,1.13),
            knot(5.5+curl,-4.8-trail,-12.1+ripple,.86),
            knot(3.75+curl,-6.05-trail,-14+ripple,.59)]
    skin.ribbon(tail, "stream", "tail")
    crest = [knot(.1,-.25,2.4,3.65),knot(.95,-.5,5.5,2.55),
             knot(2.45,-1.05,8.2,1.48),knot(1.65+curl*.17,-1.55,10.35,.9),
             knot(2.3+curl*.22,-1.9,11.9,.71),knot(4.45+curl*.24,-2.65,12.75,.54)]
    skin.ribbon(crest, "crest", "crest")
    rx,ry,rz=5.4,4.8+jet,6.15-rise*.12
    skin.oval((0,cy,cz),(rx,ry,rz),"water","core",lean=-.07,taper=.07)
    x,y,z = skin.x/rx,(skin.y-cy)/ry,(skin.z-cz)/rz
    near = skin.parts==skin.owners["core"]
    skin.paint(near & (x<-.49) & (z>.48) & (y>.12) & (x+.48*z<-.28), "glaze", "core")
    for sign in (-1,1):
        mask = ((x-sign*.39)/.215)**2 + ((z-.03)/.245)**2 < 1
        skin.paint(near & (y>.51) & mask, "light", "eyes")
    if jet>0:
        # A bright outlet stays attached to the surface. Travel starts in the game.
        skin.oval((0,cy+ry*.95,cz-.5),(1.2,jet+.4,1.05),"glaze","core")
    return skin, {"center":[0,cy,cz], "tail_tip":tail[-1][:3], "crest_tip":crest[-1][:3],
                  "outlet":[0,cy+ry*.95+jet+.4,cz-.5]}
