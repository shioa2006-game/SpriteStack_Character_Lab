"""Align the lab display at 85% and the formal model at the same foot origin."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from exporters.guildward.profile import ROOT, DIRECTIONS
from spritestack.character import read_json


def tile(folder, clip, row, frame, demo=False):
    path = folder / ("metadata.json" if clip == "idle" else clip + ".json")
    if not path.exists() and clip == "idle":
        path = folder/"idle.json"
    meta = read_json(path)
    moving = clip in meta.get("animations", {})
    data = meta["animations"][clip] if moving else meta["neutral"]
    w,h = data["cell"]
    x,y = (frame*w,row*h) if moving else (row*w,0)
    with Image.open(folder/(clip+".png")) as sheet:
        im = sheet.crop((x,y,x+w,y+h))
    factor = .85 if demo else 1
    return im.resize(tuple(round(v*factor) for v in (w,h)),Image.Resampling.NEAREST), [round(v*factor) for v in data["anchor"]]


def plate(folder, out):
    old = ROOT/"guildward-lab/gw30"
    canvas = Image.new("RGB",(540,420),"#d4caba")
    draw = ImageDraw.Draw(canvas)
    for k,(clip,f) in enumerate((("idle",0),("walk",2),("attack",5))):
        for demo in (True, False):
            row=k*2+int(not demo)
            draw.text((4,row*68+2),f"{clip} F{f}   {'Lab x0.85' if demo else 'gw-render/1.0'}",fill="#322d32")
            for i,d in enumerate(DIRECTIONS):
                at=np.array([32+68*i,55+68*row])
                block,bp=tile(old/("stone_pillar" if k==1 else "wooden_crate"),"beam" if k==1 else "idle",i,0)
                canvas.paste(block,tuple(at+[0,8]-bp),block)
                im,p=tile(old/"rico" if demo else folder,clip,i,f,demo)
                canvas.paste(im,tuple(at-p),im)
    canvas.save(out)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rico",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    plate(args.rico,args.out)
