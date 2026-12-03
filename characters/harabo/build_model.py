"""Harabo's three appearances share one body, posture and facial construction."""
import argparse
import json
from pathlib import Path

import numpy as np

from characters.voxel_shapes import Volume


def body(v):
    hips = v.oval((0, -.06, 9.11), (4.72, 2.10, 1.66), 4)
    v.paint(hips, "trousers", "pelvis")
    # Trouser legs run straight into wide, low shoes. The small gap survives at 1×.
    for side, sign in (("R", -1), ("L", 1)):
        x = sign * 2.85
        leg = v.oval((x, 0, 5.48), (1.94, 1.81, 4.09), 6)
        v.paint(leg & (v.z < 5.70), "trousers", "shin_" + side)
        v.paint(leg & (v.z >= 5.70), "trousers", "thigh_" + side)
        shoe = v.oval((x + sign * .60, .63, .96), (2.53, 2.82, 1.16), 5)
        v.paint(shoe, "shoes", f"boot_{side}")

    waist, shoulders = 9.1, 18.45
    coat = v.oval((0, -.02, (waist + shoulders)/2), (4.68, 2.50, 5.04), 5)
    v.paint(coat, "jacket", "chest")
    # The pale vertical at the collar opens again into a broad panel at the hem.
    opening = np.interp(v.z, [9.1, 10.1, 13.2, 14.0, 16.0, 17.4, 18.5],
                       [1.8, 2.0, 2.0, .55, .55, 1.06, 1.12])
    front = coat & (v.y > .9) & (np.abs(v.x) < opening)
    v.paint(front, "shirt", "chest")
    for side, sign in (("R", -1), ("L", 1)):
        # Each folded lapel has a dark edge along the shirt and joins the back collar.
        lapel = coat & (v.y > 1.40) & (v.z > 13.1)
        fold = sign * v.x - (.66 + .31 * (v.z - 13.1))
        v.paint(lapel & (fold >= 0) & (fold < .55), "lapel", "chest")
        x = sign * 5.78
        for part, low, high in (("upper", 14.25, 17.95), ("fore", 10.46, 14.87)):
            sleeve = v.oval((x, .03, (low+high)/2), (1.48, 1.57, (high-low)/2+.13), 4)
            v.paint(sleeve, "jacket", f"{part}_{side}")
        hand = v.oval((x, .22, 9.69), (1.36, 1.37, 1.39), 4)
        v.paint(hand, "skin", "hand_" + side)
    v.paint(v.oval((0, -.04, 18.72), (2.70, 1.85, 1.90), 3), "skin", "chest")


def head(v, style):
    x, y, z = v.x, v.y, v.z
    # Embed the pivot inside the collar. The chest keeps the outer wall of the neck.
    v.paint(v.oval((0, 0, 19.55), (1.35, 1.12, 1.85)), "skin", "head")
    face = v.oval((0, .03, 24.28), (4.67, 3.42, 5.00), 3.7)
    v.paint(face, "skin", "head")
    for sign in (-1, 1):
        ear = v.oval((sign*4.59, .40, 22.68), (.71, 1.06, 1.23), 3)
        v.paint(ear, "skin", "head")
    eyes = face & (y > 2.0) & (np.abs(np.abs(x) - 2.45) < .83) & (np.abs(z-25.2) < .70)
    v.paint(eyes, "eyes", "head")
    nose = v.oval((0, 3.49, 23.67), (.50, .67, 1.02), 3.0)
    v.paint(nose, "nose", "head")
    lips = face & (y > 2.0) & (np.abs(x) < 1.76) & (np.abs(z-21.63) <= .34)
    v.paint(lips, "mouth", "head")

    shell = v.oval((0, -.25, 25.13), (5.12, 3.78, 4.68), 3.5)
    horseshoe = (y < -.70) | ((abs(x) > 4.03) & (y < 2.08))
    # Bare across the front and crown, horseshoe hair below the crown around the nape.
    v.paint(shell & horseshoe & (z < 28.12) & (z > 21.38 + .21*y), "hair", "head")
    for sign in (-1, 1):
        temple = v.oval((sign*4.57, 1.17, 25.01), (1.01, 1.55, 2.71), 4)
        v.paint(temple, "hair", "head")
    if style == "normal":
        return
    if style == "wig":
        cap = v.oval((0, -.18, 26.12), (5.31, 3.86, 4.13), 4.0)
        hairline = np.where(y > .72, 26.82, 23.18 + .32*y)
        v.paint(cap & (z > hairline), "hair", "head")
        v.paint(cap & (z > 29.36), "chestnut", "head")
        return

    # The fringe crosses the forehead towards the wearer's right temple.
    crown = v.oval((-.20, -.25, 26.50), (5.68, 4.07, 4.84), 2.9)
    fringe = np.minimum(27.78, 27.57 + .47*x)
    edge = np.where(y > .56, fringe, 22.22 + .16*y)
    hair = crown & (z > edge)
    v.paint(hair, "hair", "head")
    parting = .68*x + z - 26.98
    v.paint(hair & (parting > .5) & (z > 26.08+.25*x) &
            (z > 27.70-.71*y), "chestnut", "head")
    # A short warm streak follows the sweep over the darker temple lock.
    streak = (abs(z - (28.66 + .52*x)) < .41) & (x < -.65) & (x > -3.98)
    v.paint(hair & streak & (y > 2.21), "strand", "head")
    lock = v.oval((-4.56, 1.51, 25.50), (1.12, 1.27, 2.77), 2.7)
    v.paint(lock, "hair", "head")


def build(config):
    v = Volume(config)
    body(v)
    head(v, config["appearance"])
    return v.material, v.part


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--form", choices=("normal", "wig", "kim"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    manifest = Path(__file__).parent / args.form / "character.json"
    materials, parts = build(json.loads(manifest.read_bytes()))
    args.out.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(args.out / "materials.npz", slices=materials)
    np.savez_compressed(args.out / "part_ids.npz", parts=parts)
