"""Garment and head construction shared by the five town residents."""
import numpy as np

from characters.guild_tailoring import bar, ell, local_space


def face(v, radii, pitch, eye_spacing, nose, elderly=False):
    """Face forward in the head joint's local frame. Return this frame for headwear."""
    h = local_space(v, v.joints["head"], 0, pitch)
    w, d, height = radii
    ell(h, (0, .2, 0), radii, "skin", "head", 2.35)
    fringe = height * .62 + .18 * h.x
    hair = h.oval((0, -.20, .27), (w+.16, d+.15, height+.28))
    h.paint(hair & ((h.y < .32) | (h.z > fringe)), "hair", "head")
    for sign in (-1, 1):
        ell(h, (sign*w, 0, -.12), (.5, .68, .78), "skin", "head")
        ell(h, (sign*eye_spacing, d+.05, .50), (.61, .48, .60), "eye", "head", 2.5)
        bar(h, (sign*(eye_spacing-.44), d-.05, 1.43),
            (sign*(eye_spacing+.48), d-.25, 1.35), .32, "hair", "head")
        if elderly:
            bar(h, (sign*(eye_spacing+.48), d-.14, .13),
                (sign*(eye_spacing+.90), d-.46, -.12), .26, "mouth", "head")
    ell(h, (0, d+.25, -.17), (.65, nose, .66), "skin", "head")
    bar(h, (-.73, d-.04, -1.23), (.67, d, -1.16), .34, "mouth", "head")
    return h


def jacket(v, waist, shoulder, widths, depth, cloth):
    """Slightly tapered work shirt with an open neck and rounded hem."""
    t = np.clip((v.z-waist)/(shoulder-waist), 0, 1)
    w = widths[0] + (widths[1]-widths[0])*t
    profile = (abs(v.x)/w)**2.5 + (abs(v.y)/depth)**2.5
    shirt = (profile < 1) & (v.z >= waist-.76+.14*v.x**2/w**2)
    shirt &= v.z < shoulder+1.0-1.05*(v.x/w)**2
    v.paint(shirt, cloth, "chest")
    ell(v, (0, .08, shoulder+.82), (1.68, 1.48, 2.0), "skin", "chest")
    return shirt


def long_skirt(v, waist, hem, top_radii, hem_radii, cloth, edging):
    """A flared, folded volume; its back remains continuous under an apron or shawl."""
    angle = np.arctan2(v.x, v.y)
    t = np.clip((waist-v.z)/(waist-hem), 0, 1)
    w, d = (a+(b-a)*t for a,b in zip(top_radii, hem_radii))
    fold = np.cos(6*angle+.3)
    r = np.hypot(v.x/w, (v.y+.12)/d) * (1+.045*t*fold)
    bottom = hem + .28*fold
    shell = (r < 1) & ((r > .70) | (t < .26)) & (v.z > bottom) & (v.z <= waist+.5)
    v.paint(shell, cloth, "pelvis")
    v.paint(shell & (abs(v.z-bottom-.77) < .28), edging, "pelvis")
    return angle, r
