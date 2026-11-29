"""Nagi's open mountain coat, high ponytail and single left-handed feather fan."""

import numpy as np

from characters.voxel_shapes import Volume, model_cli


def feather_fan(v, face_normal):
    grip = v.joints["hand_L"]
    # Local axes: across the fan, normal of its face, and up the canted handle.
    normal = np.asarray(face_normal) / np.linalg.norm(face_normal)
    across = np.cross(normal, [0, 0, 1])
    up = np.array([0, 0, 1])
    axis = .18 * across + up
    crown = grip + 6.25 * axis
    butt = grip - 12.5 * axis
    paint, rod = v.paint, v.rod
    paint(rod(butt, crown, .57, .76), "walnut", "fan")
    for h, radius in [(-12.35, .72), (-6.2, .70), (-2.2, .75), (2.3, .82), (5.85, 1.1)]:
        point = grip + h * axis
        paint(rod(point-.39*axis, point+.39*axis, radius), "gold", "fan")

    # Curved lenticular vanes overlap at their roots but split at their hooked tips.
    # Each blade has an ivory raised shaft, a convex front and a shaded rear.
    delta = v.xyz - crown
    u, depth, height = (delta @ vec for vec in (across, normal, up))
    for index, (angle, length) in enumerate([(-34,9.3),(-22,11.2),(-9,12.4),
                                              (6,13.2),(22,13.6),(39,12.6),(56,11.2)]):
        theta = np.radians(angle)
        sine, cosine = np.sin(theta), np.cos(theta)
        length *= .93
        along = u*sine + height*cosine
        t = np.clip(along/length, 0, 1)
        lateral = u*cosine - height*sine - (1.55*t**3 - .30*t)
        width = .43 + 1.27*np.sin(np.pi*t)**.79 + .30*t - .58*t**5
        center = -.058*abs(angle)*t**1.4 + .43*np.sin(np.pi*t)
        thick = .49 + .48*np.sin(np.pi*t)
        vane = ((along >= -.15) & (along <= length) &
                ((lateral/width)**2 + ((depth-center)/thick)**2 < 1))
        paint(vane, "ivory", "fan")
        paint(vane & (lateral < (-.18 if index%2 else -.42)), "quill", "fan")
        paint(vane & (abs(lateral) < .32) & (t < .92), "shaft glint", "fan")

    # Raised gilt scrolls at the throat: a central boss and two inward-curling arms.
    for side in (-1, 1):
        points = [(0,-.4),(.95,.45),(2.05,1.0),(2.38,1.9),(1.88,2.38),(1.42,1.97)]
        v.path([crown + side*s*across + h*up + .63*normal for s,h in points], .52, "gold", "fan")
    paint(v.oval(crown + .55*normal, (1.15,.93,1.25), 1.45), "gold", "fan")
    # A short ochre pennant and knot hang off the fitting, clear of the free hand.
    knot = crown + 1.85*across
    v.path([knot,knot+1.1*across-1.5*up,knot+1.8*across-2.1*up], .42, "cord", "fan")
    paint(rod(knot+1.8*across-2.1*up,knot+3.1*across-3.9*up,.62,.33),"yamabuki","fan")
    paint(v.oval(grip, (1.00,1.02,1.01), 2.6), "skin", "hand_L")


def build(config):
    v = Volume(config)
    oval, rod, paint, j = v.oval, v.rod, v.paint, v.joints
    x, y, z = v.x, v.y, v.z
    for side in ("R","L"):
        knee, ankle = j["knee_"+side], j["ankle_"+side]
        v.limb(side,"hip","knee",1.45,1.22,"umber","thigh")
        paint(oval(knee+[0,-.19,.88], (1.36,1.22,1.37)), "umber", "thigh_"+side)
        v.limb(side,"knee","ankle",1.09,.78,"wrap","shin")
        # Binding covers the gathered trouser cuff, including its forward lip.
        paint(oval(knee, (1.25,1.32,.84), 3), "wrap", "shin_"+side)
        boot = ankle + .23*(knee-ankle)
        paint(rod(ankle,boot,.96,1.07),"hide","shin_"+side)
        paint(oval(boot,(1.15,1.09,.53),3),"satchel","shin_"+side)
        v.shoe(side,1.23,1.80,"hide","umber")
    paint(oval((0,0,12.1),(2.95,2.12,2.05)), "umber","pelvis")
    # A split, flared haori. Both fronts turn around to join at the small of the back.
    drop = np.clip(13.1-z,0,8.3)
    angle = np.arctan2(x,y)
    opening = .34 + .058*drop
    radial = np.sqrt((x/(3.08+.23*drop))**2 + ((y+.10)/(2.13+.20*drop))**2)
    radial *= 1 + .045*np.cos(7*angle)
    hem = 6.05 + 1.18*np.cos(angle) + .48*np.cos(5*angle+.2)
    covered = (np.abs(angle)>opening) & (z>hem) & (z<13.35)
    # Tailor the trousers underneath the side panels to their inner surface.
    protrudes = covered & (radial >= 1)
    v.material[protrudes] = 0
    v.part[protrudes] = 0
    coat = covered & (radial<1) & (radial>.73)
    paint(coat,"yamabuki","pelvis")
    paint(coat & (np.cos(7*angle)<-.72),"ochre fold","pelvis")
    wave = hem + 1.08 + .45*np.sin(angle*11)
    paint(coat & ((abs(z-wave)<.33) | ((abs(angle)<opening+.10) & (z<9.3))),"cloud hem","pelvis")
    torso = oval((0,0,16.25),(3.33,2.22,3.98),2.40) & (z>12.40)
    paint(torso,"yamabuki","chest")
    inner = torso & (y>.37) & (abs(x-.15)<1.16+.09*(z-16))
    paint(inner,"linen","chest")
    paint(inner & (abs(x+.27*(z-16))<.30),"ochre fold","chest")
    paint(oval((0,.02,12.7),(3.15,2.37,.93),3.1),"sash","pelvis")
    paint(rod((1,2.15,12.7),(2.05,2.62,9.7),.83,.65),"sash","pelvis")
    paint(oval((-.48,2.26,12.83),(.73,.35,.60),3.3),"gold","pelvis")
    bag = oval((-3.12,-.1,11.1),(1.57,1.66,1.83),3.1)
    paint(bag,"satchel","pelvis")
    paint(bag & (z>11.73),"hide","pelvis")
    paint(oval((-3.46,1.28,11.45),(.53,.45,.49)),"gold","pelvis")
    rope = (np.sqrt(((x+2.94)/1.23)**2 + ((z-10.18)/1.78)**2)-1)**2 + ((y-1.57)/1.63)**2 < .32**2
    paint(rope,"cord","pelvis")

    for side in ("R","L"):
        sh, el, hand = (j[k+"_"+side] for k in ("shoulder","elbow","hand"))
        v.limb(side,"shoulder","elbow",1.24,.93,"skin","upper")
        paint(rod(sh,sh+.22*(el-sh),1.30,1.24),"yamabuki","upper_"+side)
        v.limb(side,"elbow","hand",.95,.68,"skin","fore")
        paint(rod(el+.13*(hand-el),el+.86*(hand-el),1.04,.83),"hide","fore_"+side)
        paint(rod(el+.36*(hand-el),el+.46*(hand-el),1.04,.98),"satchel","fore_"+side)
        paint(oval(hand,(.89,.90,.90)), "skin","hand_"+side)
    paint(oval((0,.12,19.7),(3.24,2.52,1.14)), "linen","chest")
    paint(rod((-1.6,-1.6,19.7),(-2.4,-3.28,16.4),.83,.61), "linen","chest")

    paint(oval((0,.15,23.13),(3.08,2.73,3.23),2.25),"skin","head")
    fringe = oval((0,-.20,24.24),(3.48,2.92,3.03),2.12)
    paint(fringe & ((y<.99) | (z>24.62+.18*x+.34*np.cos(1.67*x))),"ink","head")
    for side in (-1,1):
        paint(rod((side*2.68,1.19,24.65),(side*3.04,.94,21.28),.86,.40),"ink","head")
    for sign, iris in [(-1,"right eye"),(1,"left eye")]:
        paint(oval((sign,2.62,23.88),(.88,.66,.92),2.5),"skin","head")
        paint(oval((sign,3.05,23.75),(.47,.60,.86),2.6),"skin","head")
        cheek = oval((sign*1.73,2.71,23.38),(.52,.85,1.02),2.5)
        paint(cheek & (v.material==0),"skin","head")
        iris_patch = oval((sign*.85,3.12,23.60),(.55,.49,.88),2.6)
        paint(iris_patch & (v.material==v.colors["skin"]),iris,"head")
    paint(oval((0,2.68,22.68),(.5,.48,.55)),"skin","head")
    # High tie, raised first arc, then two unequal sweeps behind the right shoulder.
    base = np.array([-.42,-2.47,26.13])
    paint(oval(base,(1.2,1.02,1.05)), "gold","head")
    for offset, end in [(-.57,[-6.18,-5.75,19.45]),(.62,[-4.18,-7.05,17.65])]:
        arc = base+[offset,-1.55,1.08]
        middle = base+[offset-1.07,-3.05,-.75]
        bend = base+[offset-2.33,-4.00,-4.72]
        paint(rod(base,arc,.94,1.20) | rod(arc,middle,1.20,1.42) |
              rod(middle,bend,1.42,1.02) | rod(bend,end,1.02,.34),"tail","head")
    # Four folded sails around a stud, on her anatomical right temple.
    pin = np.array([-2.94,1.28,25.14])
    horizontal = np.array([.72,.69,0])
    for i in range(4):
        theta = np.pi/4 + i*np.pi/2
        direction = horizontal*np.cos(theta) + np.array([0,0,np.sin(theta)])
        bend = horizontal*(-np.sin(theta)) + np.array([0,0,np.cos(theta)])
        paint(rod(pin+.22*direction,pin+1.54*direction+.30*bend,.31,.58),
              "cloud hem" if i%2 else "gold","head")
    paint(oval(pin+[-.18,.28,0],(.47,.48,.48)), "gold","head")
    end = [-4.75,-2.76,20.25]
    v.path([pin,[-3.63,.17,23.75],[-4.03,-1.25,22.19],end],.40,"cord","head")
    paint(rod(end,[-5.16,-3.12,19.42],.52,.35),"cord","head")
    feather_fan(v, config["attack"]["tuning"]["weapon_axis"])
    return v.material, v.part


if __name__ == "__main__":
    model_cli(build, __file__)
