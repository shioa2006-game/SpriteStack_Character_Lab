"""Resident compass at 1x, with a side-by-side silhouette and staff comparison."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from research.guildhall.residents.build import RESIDENTS

NAMES = ("HANS", "PECK", "BORO", "YOSHINO", "TSURU")


def compare(out, work=None):
    left, top, cell = 62, 22, 64
    plate = Image.new("RGB", (left + 8*cell, top + 6*cell + 22), "#ece6d9")
    draw = ImageDraw.Draw(plate)
    font = ImageFont.load_default(size=11)
    for i, d in enumerate(("S","SW","W","NW","N","NE","E","SE")):
        draw.text((left+32+i*cell,5),d,anchor="mt",font=font,fill="#374440")

    def row(y):
        draw.rectangle((0,y,plate.width,y+63),fill="#d7d2c3")
        draw.rectangle((0,y+57,plate.width,y+63),fill="#baafa0")
        draw.line((0,y+57,plate.width,y+57),fill="#948979")

    def sheet(name):
        path = work/name/"idle" if work and name in RESIDENTS else Path("docs/assets")/name
        with Image.open(path/"idle.png") as pic:
            return pic.convert("RGBA")

    for i, (key, label) in enumerate(zip(RESIDENTS,NAMES)):
        y=top+cell*i
        row(y)
        draw.text((5,y+34),label,font=font,fill="#374440")
        sprite=sheet(key)
        plate.paste(sprite,(left,y),sprite)
    y=top+5*cell+20
    draw.text((6,y-17),"FRONT  /  SHARED FLOOR",font=font,fill="#374440")
    row(y)
    for i,key in enumerate(("mimoza","turu","hans","miner","kid","elder","dora","tonbo")):
        sprite=sheet(key).crop((0,0,64,64))
        plate.paste(sprite,(left+cell*i,y),sprite)
    plate.save(out)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    compare(args.out,args.work)
