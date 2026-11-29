"""Compare eight headings on the same native-pixel floor with 14-unit tile outlines."""
import argparse
from pathlib import Path
from math import sin,cos,radians

from PIL import Image, ImageDraw
from monsters.biped import read
from objects.bake import DIRECTIONS

NAMES = ("gard","goblin","slime","wisp","wolf")


def lineup(out,work=None):
    plate = Image.new("RGB",(64*len(NAMES),8*64))
    draw = ImageDraw.Draw(plate)
    for row,(d,deg) in enumerate(DIRECTIONS.items()):
        theta = radians(deg)
        for col,name in enumerate(NAMES):
            src = work/name/"idle" if work and name in NAMES[2:] else Path("docs/assets")/name
            layout = read(src/"metadata.json")["neutral"]
            w,h = layout["cell"]
            ox,oy = 32+col*64,57+row*64
            draw.rectangle((col*64,row*64,col*64+63,row*64+63),fill="#d3e0e5")
            for u,v in ((-1,0),(0,-1),(0,0),(1,0),(0,1)):
                corners=[]
                for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
                    x,y=14*(u+a),14*(v+b)
                    corners.append((ox+1.5*(x*cos(theta)+y*sin(theta)),
                                    oy+1.5*sin(radians(24))*(-x*sin(theta)+y*cos(theta))))
                draw.polygon(corners,outline="#aebfc8")
            draw.ellipse((ox-8,oy-1,ox+8,oy+2),fill="#a2b9c5")
            with Image.open(src/"idle.png") as sheet:
                tile=sheet.crop((row*w,0,(row+1)*w,h))
                plate.paste(tile,(ox-layout["anchor"][0],oy-layout["anchor"][1]),tile)
    plate.save(out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--work",type=Path)
    args=p.parse_args()
    lineup(args.out,args.work)
