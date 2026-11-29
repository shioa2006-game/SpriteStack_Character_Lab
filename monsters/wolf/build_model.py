"""Four planted paws, a tucked flank, a coarse blue saddle and a layered winter ruff."""
import numpy as np

from monsters.lake_shapes import Skin


def build(spec, key):
    chest, hip, reach, push, jaw, tail_swing, gait, *landing = key
    v = Skin(spec)
    joints = {}
    step = spec["stride"]
    for label, sign in (("R",-1), ("L",1)):
        for fore in (False,True):
            part = ("fore_" if fore else "hind_")+label
            x = sign*(2.77 if fore else 2.02)
            base = (4.85 if fore else -5.25) + sign*(1.0 if fore else -.95)
            dy = dz = 0
            if gait>=0:
                # Opposite hind foot reaches and supports at the same phase.
                phase = (int(gait)+(0 if (fore == (label=="L")) else 3)) % 6
                dy = (1.5, .5, -.5, -1.5, -.9, .9)[phase]*step
                dz = (0,0,0,0,2.65,2.15)[phase]
            elif landing:
                dy,dz = landing[:2] if fore else landing[2:]
            sole = np.array([x, base+dy, dz])
            joints[part] = sole.tolist()
            upper = np.array([x*.86, (4.4 if fore else -5.2)+push*.58, (13.1+chest if fore else 12.25+hip)])
            ankle = sole + [0,-.72,2.45]
            if fore:
                elbow = .53*upper+.47*ankle + [0,-1.08,0]
                v.segment(upper,elbow,2.35,1.36,"ruff",part,width=.8)
                v.segment(elbow,ankle,1.38,.89,"leg",part)
            else:
                knee = .66*upper+.34*ankle+[0,1.8,.1]
                hock = .27*upper+.73*ankle+[0,-2,.15]
                v.segment(upper,knee,2.5,1.78,"flank",part,width=.86)
                v.segment(knee,hock,1.64,1.0,"leg",part)
                v.segment(hock,ankle,1.01,.83,"sock",part)
            v.segment(ankle,sole+[0,0,1.06],.85,1.03,"sock",part)
            v.oval(sole+[0,.28,1.05],(1.24,1.65,1.08),"paw",part)
    # Root and distal tail curve in opposite directions as it settles.
    tail = [[0,-7.8+push*.55,12.1+hip,2.0], [.35,-10.7+push*.48,10.9+hip,2.15],
            [1.05+tail_swing*.4,-13.6+push*.30,9.0+hip*.6,2.35],
            [1.85+tail_swing,-16+push*.18,9.6+hip*.3,1.72],
            [2.1+tail_swing*1.35,-18+push*.1,11.9+tail_swing*.35,.46]]
    v.ribbon(tail,"tail","brush",width=.89)
    # Slope down toward the tucked belly, then back up over the haunches.
    rump_y=-4.7+push*.55
    shoulder_y=3.25+push*.76
    v.oval((0,rump_y,12.4+hip),(3.5,4.9,4.0),"flank","loin")
    v.segment([0,rump_y,13.25+hip],[0,shoulder_y,14+chest],3.04,3.75,"flank","loin",width=.93)
    v.oval((0,shoulder_y,13.25+chest),(3.95,4.8,5.35),"ruff","chest",lean=.20)
    # Bound the saddle to the occupied surface, leaving a clean light underside.
    coat=(v.parts==v.owners["loin"]) | (v.parts==v.owners["chest"])
    saddle = v.z > 14.85+.065*v.y + .37*np.abs(v.x)+.45*np.sin(v.y*.9)
    v.paint(coat & saddle,"saddle","loin")
    # Jagged ruff and cheek tufts keep the side view angular, with no pixel noise.
    head_y=8.15+reach+push
    head_z=16.15+chest
    for sign in (-1,1):
        for i in range(3):
            start=[sign*(2.3+.13*i), shoulder_y+2.1-i*1.35, 16.8+chest-i*.21]
            end=[sign*(3.9+.17*i), shoulder_y-1.15-i*1.40, 13.9+chest-i*.34]
            v.segment(start,end,1.65,.22,"ruff" if i%2==0 else "leg","chest")
    v.segment([0,shoulder_y+.2,15.85+chest],[0,head_y,head_z],3.55,2.56,"ruff","chest")
    v.oval((0,head_y,head_z),(3.06,3.15,3.0),"mask","head",lean=-.24)
    for s in (-1,1):
        v.segment([s*2,head_y-.55,head_z+.12],[s*3.17,head_y-2.08,head_z-1.8],
                  1.15,.22,"ruff","head")
        v.segment([s*1.85,head_y-.45,head_z+1.7],[s*2.87,head_y-.9,head_z+6.45],
                  1.32,.26,"ear","head",width=.96)
        v.segment([s*1.99,head_y+.37,head_z+2.45],[s*2.66,head_y-.49,head_z+5.53],
                  .66,.15,"inner","head")
    v.segment([0,head_y+1.75,head_z-1.5-jaw*.25],[0,head_y+4.5,head_z-1.72-jaw],
              1.17,.69,"ruff","jaw",width=1.11,depth=.75)
    v.segment([0,head_y+1.45,head_z-.42],[0,head_y+4.95,head_z-1.12],
              1.97,.99,"ruff","head",depth=.8)
    v.oval((0,head_y+4.98,head_z-.92),(1.05,.83,.77),"nose","head")
    for s in (-1,1):
        v.oval((s*1.84,head_y+1.94,head_z+.55),(.75,.79,.64),"nose","head")
        v.oval((s*1.97,head_y+2.19,head_z+.65),(.58,.69,.51),"amber","eyes")
    # The snow shadow is on the underside of the brush only.
    v.paint((v.parts==v.owners["brush"]) & (v.z<9.45+hip*.45), "sock","brush")
    joints.update(nose=[0,head_y+5.8,head_z-.92], shoulder=[0,shoulder_y,13.25+chest],
                  tail_tip=tail[-1][:3])
    return v,joints
