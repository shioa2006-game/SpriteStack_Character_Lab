"""A single puddle height field with a travelling compression wave and attached surface markings."""
import numpy as np

from monsters.lake_shapes import Skin


def build(spec, key):
    skin = Skin(spec)
    # Independently place the front rim, center of mass and trailing edge.
    front, center, rear, lift, spread = key
    y = skin.y / .86
    base_y = np.interp(y, [-50, -8+rear, center, 7.5+front, 50], [-50,-8,0,7.5,50])
    x = skin.x / (.78*(1+spread))
    angle = np.arctan2(base_y / 7.3, x / 9.8)
    radius = np.hypot(x / 9.8, base_y / 7.3)
    lobes = 1 + .10*np.cos(5*angle+.65) + .055*np.sin(3*angle-.25) + .05*np.cos(2*angle)
    r = radius/lobes
    dome = np.maximum(0, 1-(x/8.4)**2-((base_y+.65)/6.9)**2)
    height = (.25 + 1.7*np.sqrt(np.maximum(0,1-r*r))
              + (5.8+lift)*dome**.79 + .50*np.exp(-((r-.83)/.11)**2))
    z = skin.z
    body = (r<=1) & (z>=0) & (z<height)
    skin.paint(body, "jade", "gel")
    skin.paint(body & (dome<.34), "rim", "gel")
    skin.paint(body & (r>.86) & (z>height-.8), "edge", "gel")
    # Glints and eyes live in body coordinates, including during a ram.
    shine = ((x+3.15)/2.15)**2+((base_y+.35)/2.4)**2
    skin.paint(body & (shine<1) & (z>height-1.05), "shine", "gel")
    for sign in (-1,1):
        eye = ((x-sign*2.88)/1.18)**2 + ((z-(3.7+lift*.45))/1.24)**2
        skin.paint(body & (eye<1) & (base_y>2.7) & (z>height-1.5), "eye", "eyes")
    face = [0, .86*np.interp(4.1,[0,7.5],[center,7.5+front]), 4.5+lift*.45]
    return skin, {"face":face, "front":[0,.86*(7.5+front),0], "mass":[0,.86*center,4+lift/2],
                  "rear":[0,.86*(-8+rear),0]}
