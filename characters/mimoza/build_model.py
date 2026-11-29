"""Mimoza welcomes visitors with a lifted face and overlapping hands at her waist."""
import numpy as np

from characters.guild_tailoring import bar, ell, legs, local_space, sleeve
from characters.voxel_shapes import Volume, model_cli


def dress(v):
    x,y,z = v.x,v.y,v.z
    angle = np.arctan2(x, y)
    flare = np.clip((13.6-z)/10,0,1)
    fold = np.cos(8*angle+.3)
    radius = np.hypot(x/(2.8+2.7*flare), (y+.12)/(2.0+1.55*flare))*(1+.035*fold)
    hem = 3.55 + .28*fold + .20*np.cos(angle)
    skirt = (z>hem) & (z<13.7) & (radius<1) & ((radius>.71)|(z>11.3))
    v.paint(skirt,"leaf","pelvis")
    v.paint(skirt & (abs(z-hem-.68)<.30),"hem","pelvis")
    # Curved over-panel follows the volume of the dress, with a scalloped lower seam.
    bottom = 5.0+.45*abs(angle)+.20*np.cos(9*angle)
    apron = (abs(angle)<1.06) & (z>bottom) & (z<14) & (radius<1.13) & (radius>.81)
    v.paint(apron,"cream","pelvis")
    v.paint(apron & (abs(z-bottom-.68)<.24),"seam","pelvis")
    v.paint(apron & (abs(x-1.42)<1.18) & (z>8) & (z<10.4) & ((z>9.85)|(abs(x-1.42)>.90)),"seam","pelvis")
    torso = v.oval((0,0,16.55),(3.03,2.1,4.45),2.3) & (z>12.8)
    v.paint(torso,"leaf","chest")
    bib = (abs(x)<1.55+.11*(z-14)) & (y>1.05)
    v.paint(torso & bib,"cream","chest")
    ell(v,(0,-.04,13.1),(3.04,2.29,.85),"pine","pelvis",3)
    # Crossed apron ties and bow appear above the wide green back.
    for sign in (-1,1):
        bar(v,(sign*1.83,-1.1,19.68),(-sign*1.8,-1.84,13.45),.41,"cream","chest")
        ell(v,(sign*.97,-2.25,13.1),(1.04,.57,.67),"pine","pelvis")
        bar(v,(0,-2.25,13.0),(sign*1.62,-2.82,10.0),.48,"pine","pelvis",.38)
    ell(v,(0,.1,20.05),(2.1,1.85,1.0),"cream","chest")
    ell(v,(0,1.81,19.88),(.76,.6,.65),"pine","chest")


def welcoming_face(v):
    head = local_space(v, (0, .18, 24.2), 0, 10)
    x, y, z = head.x, head.y, head.z
    face = head.oval((0, .45, -.03), (3.28, 2.64, 3.38), 2.35)
    head.paint(face, "skin", "head")

    # The crown opens into two curtains from a part above her left brow.
    # Leave the forehead and both cheeks in front of the side locks.
    # The hair falls below the jaw at the nape. Its crown curves up from
    # the fringe, then narrows into the undercurl between the shoulders.
    rear = np.clip((.9 - y) / 2.55, 0, 1)
    width = 3.93 - .56 * rear
    height = 3.92 + 1.43 * rear
    middle = .15 - .60 * rear
    cap = ((abs(x) / width) ** 2.1 + (abs(y + .40) / 3.40) ** 2.1
           + (abs(z - middle) / height) ** 2.1 <= 1)
    cap |= head.oval((0, .81, 2.10), (2.88, 2.15, 3.52), 1.80)
    fringe = 3.05 - .61 * abs(x - .45)
    behind = (y < .58) | ((abs(x) > 2.80) & (y < 1.62))
    hair = cap & (behind | (z > fringe))
    head.paint(hair, "honey", "head")
    # Sweep the outer locks in towards the nape. The darker ends describe
    # the turn under the jaw when the face is hidden.
    sweep = np.arctan2(x, -y - .40) - .075 * z
    undercurl = z < -2.58 + .46 * np.cos(3 * sweep)
    head.paint(hair & (y < .35) & undercurl, "umber lock", "head")
    gleam = (abs(sweep + .46 + .15 * np.cos(z)) < .33) & (z > -.62) & (z < 3.75)
    head.paint(hair & (y < -.55) & gleam, "straw", "head")
    lock_edge = (abs(sweep - .56 - .09 * z) < .20) & (z < .88)
    head.paint(hair & (y < -.70) & lock_edge, "umber lock", "head")
    for sign in (-1, 1):
        head.path([(.32, .98, 4.92), (sign*1.25, 1.77, 3.65),
                   (sign*2.39, 2.05, 2.75), (sign*3.14, 1.65, 1.78)],
                  .49, "straw", "head")
        bar(head, (sign*3.12, 1.48, 1.82), (sign*3.63, .99, -.80),
            .86, "honey", "head", .93)
        bar(head, (sign*3.63, .99, -.80), (sign*2.94, 1.02, -2.86),
            .93, "honey", "head", .55)
        bar(head, (sign*3.00, 1.92, 1.45), (sign*3.33, 1.88, -1.38),
            .65, "umber lock", "head", .75)
        bar(head, (sign*3.33, 1.88, -1.38), (sign*2.68, 1.78, -2.82),
            .75, "honey", "head", .52)
        bar(head, (sign*3.46, .48, -.80), (sign*3.0, .70, -2.95),
            .48, "straw", "head", .36)

        # Each eye lies on a broad warm lid; the outer cheeks turn into profile.
        ell(head, (sign*1.44, 2.75, .64), (.85, .44, .61), "ivory", "head")
        ell(head, (sign*1.25, 3.11, .65), (.81, .46, .81), "eye", "head", 3)
        bar(head, (sign*.94, 2.70, 1.65), (sign*1.88, 2.44, 1.78),
            .25, "honey", "head", .22)
        ell(head, (sign*2.13, 2.51, -.54), (.59, .30, .36), "rose", "head")

    ell(head, (0, 2.97, -.25), (.48, .53, .54), "skin", "head")
    smile = head.oval((0, 2.82, -1.32), (1.20, .63, .64))
    head.paint(smile & (abs(z + 1.48 - .42*x*x) < .37), "smile", "head")

    pin = np.array([-3.74, 1.58, 1.71])
    ell(head, pin + [-.42, -.61, .12], (.94, .72, .76), "pine", "head")
    bar(head, pin, pin + [-.77, -1.24, -2.85], .69, "pine", "head", .42)
    bar(head, pin, pin + [-1.11, .17, -2.40], .71, "pine", "head", .46)
    ell(head, pin + [.05, .05, .05], (1.16, .81, 1.30), "pine", "head")
    for angle in np.arange(5) * 2*np.pi/5:
        petal = np.array([.67*np.cos(angle), .66*np.cos(angle), .93*np.sin(angle)])
        ell(head, pin + [-.24, .32, .10] + petal, (.60, .63, .65), "petal", "head")
    ell(head, pin + [-.55, .72, .10], (.46, .49, .45), "straw", "head")


def folded_hands(v):
    # Left palm supports the right fingers. Both wrists share the chest's breath.
    left, right = v.joints["hand_L"], v.joints["hand_R"]
    bar(v, left, left + [-1.16, .12, -.13], .73, "rose", "hand_L", .52)
    bar(v, right, right + [1.33, .18, -.28], .73, "skin", "hand_R", .46)


def build(config):
    v=Volume(config)
    legs(v,"cream","cream","shoe","seam",(1.12,.92,.89,.67),(1.11,1.62),.16)
    dress(v)
    for side in ("R","L"):
        sleeve(v,side,"leaf","cream",1.47,1.01,.23)
    welcoming_face(v)
    folded_hands(v)
    return v.material,v.part


if __name__ == "__main__":
    model_cli(build,__file__)
