"""Native-size scale proof at four diagonals. Published camera and anchors, no rescaling."""
import argparse
import math
from pathlib import Path

from PIL import Image,ImageDraw

def lineup(work,out):
    names=("gard","goblin","golem","bat","icegolem")
    plate=Image.new("RGB",(64*len(names),4*70))
    draw=ImageDraw.Draw(plate)
    dx=14*1.5/math.sqrt(2)
    dy=dx*math.sin(math.radians(24))
    for i,n in enumerate(names):
        src=Path("docs/assets")/n if n in names[:2] or work is None else work/n/"idle"
        with Image.open(src/"idle.png") as sheet:
            for r,d in enumerate((1,3,5,7)):
                x,y=i*64,r*70
                snow=n=="icegolem"
                draw.rectangle((x,y,x+63,y+69),fill="#dae4e7" if snow else "#a7ae9d")
                for u,v in ((-1,0),(0,-1),(0,0),(1,0),(0,1)):
                    cx,cy=x+32+(u-v)*dx,y+57+(u+v)*dy
                    draw.polygon([(cx-dx,cy),(cx,cy-dy),(cx+dx,cy),(cx,cy+dy)],
                                 outline="#b7c9cf" if snow else "#8d9b85")
                draw.ellipse((x+22,y+55,x+42,y+59),fill="#afc0c7" if snow else "#8b9684")
                tile=sheet.crop((64*d,0,64*d+64,64))
                plate.paste(tile,(x,y),tile)
    plate.save(out)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path);p.add_argument("--work",type=Path)
    args=p.parse_args();lineup(args.work,args.out)
