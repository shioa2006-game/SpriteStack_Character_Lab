"""The four appearances on the same 32 × 16 snow grid, followed by their two masks."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from monsters.biped import ROOT, read


def lineup(work, out):
    plate=Image.new("RGB",(6*76,8*74),"#e3ecec")
    for col,name in enumerate(("gard","wolf","boarbare","boar","boarbare","boar")):
        folder=work/name/"idle" if name.startswith("boar") else ROOT/"docs/assets"/name
        layout=read(folder/"metadata.json")["neutral"]
        ax,ay=layout["anchor"]
        w,h=layout["cell"]
        with Image.open(folder/"idle.png") as sheet:
            for row in range(8):
                panel=Image.new("RGB",(76,74),"#e3ecec")
                draw=ImageDraw.Draw(panel)
                for i in range(-6,6):
                    for j in range(-6,6):
                        x,y=38+16*(i-j),55+8*(i+j)
                        draw.polygon([(x-16,y),(x,y-8),(x+16,y),(x,y+8)],outline="#c8d8dc")
                tile=sheet.crop((w*row,0,w*(row+1),h))
                panel.paste("#353849" if col>=4 else tile,(38-ax,55-ay,38-ax+w,55-ay+h),tile)
                plate.paste(panel,(col*76,row*74))
    plate.save(out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    lineup(a.work,a.out)
