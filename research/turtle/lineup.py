"""Two neutral states and their three scale references at 1x on a 32x16 board."""
import argparse
from pathlib import Path

from PIL import Image,ImageDraw
from monsters.biped import ROOT,read
from objects.bake import DIRECTIONS


def floor(size,center):
    image=Image.new("RGB",size,"#a7ac9c")
    draw=ImageDraw.Draw(image)
    for row in range(-18,19):
        for col in range(-18,19):
            x=center[0]+(col-row)*16
            y=center[1]+(row+col)*8
            draw.polygon([(x-16,y),(x,y-8),(x+16,y),(x,y+8)],
                         fill="#bdbea8" if col==row==0 else None,outline="#939c90")
    return image


def lineup(work,out):
    names=("gard","goblin","golem","idle","overturned")
    plate=Image.new("RGB",(len(names)*84,8*68))
    for col,name in enumerate(names):
        folder=work/name if name in ("idle","overturned") else ROOT/"docs/assets"/name
        l=read(folder/"metadata.json")["neutral"]
        cell=l["cell"][0]
        with Image.open(folder/"idle.png") as sheet:
            for row in range(len(DIRECTIONS)):
                panel=floor((84,68),(42,51))
                tile=sheet.crop((row*cell,0,(row+1)*cell,cell))
                panel.paste(tile,(42-l["anchor"][0],51-l["anchor"][1]),tile)
                plate.paste(panel,(84*col,row*68))
    plate.save(out)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("work",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    lineup(a.work,a.out)
