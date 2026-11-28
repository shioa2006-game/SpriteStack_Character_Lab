"""Rebuild the guild furniture, its two projections and placement sockets."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from objects.bake import DIRECTIONS, write_json
from spritestack.character import read_json
from research.chapter1.export import export

IDS = ("quest_board", "reception_counter", "display_shelf", "guild_hearth",
       "guild_table", "smith_anvil", "cider_barrel")

def fire_overlay(off, lit):
    """Keep only visible changed pixels, including the lip's occlusion from behind."""
    a, b = np.asarray(off), np.asarray(lit)
    pixels = np.where(np.any(a != b, axis=2)[:, :, None], b, 0).astype("uint8")
    layer = Image.fromarray(pixels)
    if not np.array_equal(Image.alpha_composite(off, layer), b):
        raise ValueError("fire layer cannot reconstruct the reference")
    return layer


def build(out, ids=IDS):
    export(out, ids)
    if "guild_hearth" not in ids:
        return
    assets = out/"assets/guild_hearth"
    study = out/"study"
    with Image.open(assets/"idle.png") as off, Image.open(assets/"lit.png") as lit:
        fire_overlay(off, lit).save(study/"fire-lab.png")
    records = read_json(study/"game.json")
    meta = read_json(assets/"metadata.json")["neutral"]
    w, h = meta["cell"]
    ax, ay = meta["anchor"]
    strip = Image.new("RGBA", (w*8,h))
    with Image.open(study/"game.png") as atlas:
        for i, direction in enumerate(DIRECTIONS):
            cells = []
            for state in ("idle","lit"):
                entry = records["guild_hearth/"+state][direction][0]
                x,y,cw,ch = entry["rect"]
                dx,dy = entry["offset"]
                cell = Image.new("RGBA",(w,h))
                cell.paste(atlas.crop((x,y,x+cw,y+ch)),(ax+dx,ay+dy))
                cells.append(cell)
            strip.paste(fire_overlay(*cells),(i*w,0))
    strip.save(study/"fire-game.png")
    write_json(study/"fire.json", {"base":"guild_hearth/idle","reference":"guild_hearth/lit",
               "lab":"fire-lab.png","game":"fire-game.png","neutral":meta})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="+", choices=IDS, default=IDS)
    args = parser.parse_args()
    build(args.out, args.only)
