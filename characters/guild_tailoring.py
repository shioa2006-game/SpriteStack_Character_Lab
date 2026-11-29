"""Tailoring primitives for the three guild staff volumes. All coordinates are model XYZ."""
from copy import copy

import numpy as np


def ell(v, center, radii, material, part, power=2):
    v.paint(v.oval(center, radii, power), material, part)


def bar(v, start, end, radius, material, part, tip=None):
    v.paint(v.rod(start, end, radius, tip), material, part)


def local_space(v, center, yaw, pitch=0):
    """Paint into the same arrays through a turned, upward-tilted local frame."""
    a, b = np.radians([yaw, pitch])
    ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b)
    axes = np.array([[ca, sa*cb, -sa*sb], [-sa, ca*cb, -ca*sb], [0, sb, cb]])
    local = copy(v)
    local.xyz = (v.xyz-center) @ axes
    local.x, local.y, local.z = np.moveaxis(local.xyz, -1, 0)
    return local


def paper_plane(v, center, horizontal, up):
    """Orthonormal coordinates in a book cover or sheet, with positive depth toward its reader."""
    u = np.array(horizontal, dtype=float)
    u /= np.linalg.norm(u)
    w = np.array(up, dtype=float)
    w -= u * (w @ u)
    w /= np.linalg.norm(w)
    normal = np.cross(w, u)
    delta = v.xyz - center
    return delta @ u, delta @ w, delta @ normal


def legs(v, thigh, shin, boot, sole, widths, shoe, boot_height):
    for side in ("R","L"):
        knee, ankle = (v.joints[p+"_"+side] for p in ("knee","ankle"))
        thigh_radius, knee_radius, calf, heel = widths
        v.limb(side, "hip", "knee", thigh_radius, knee_radius, thigh, "thigh")
        v.limb(side, "knee", "ankle", calf, heel, shin, "shin")
        cuff = ankle + boot_height*(knee-ankle)
        bar(v, ankle, cuff, heel+.15, boot, "shin_"+side, calf+.13)
        ell(v, cuff, (calf+.22,calf+.2,.45), sole, "shin_"+side, 3)
        v.shoe(side, *shoe, boot, sole)


def sleeve(v, side, cloth, cuff, radius, bare, roll):
    shoulder, elbow, hand = (v.joints[p+"_"+side] for p in ("shoulder","elbow","hand"))
    fore = "fore_"+side
    v.limb(side, "shoulder", "elbow", radius, radius*.86, cloth, "upper")
    v.limb(side, "elbow", "hand", bare, bare*.68, "skin", "fore")
    end = elbow + roll*(hand-elbow)
    bar(v, elbow, end, radius*.94, cuff, fore, radius*.98)
    ell(v, hand, (bare*.83,bare*.87,bare*.86), "skin", "hand_"+side, 2.5)
