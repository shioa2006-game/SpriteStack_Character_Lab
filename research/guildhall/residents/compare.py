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


def compare_heads(before, after, out):
    """Pair whole native cels and nearest-neighbour crops around the same head coordinates."""
    cases = (("elder", "YOSHINO", "S", (25, 18, 39, 32)),
             ("hans", "HANS", "W", (20, 14, 44, 30)),
             ("hans", "HANS", "E", (20, 14, 44, 30)))
    directions = ("S", "SW", "W", "NW", "N", "NE", "E", "SE")
    left, top, width, height = 65, 42, 226, 106
    plate = Image.new("RGB", (left+2*width, top+len(cases)*height), "#eee9de")
    draw = ImageDraw.Draw(plate)
    ink = "#35413c"
    font = ImageFont.load_default(size=12)
    for column, title in enumerate(("Before", "After")):
        x = left+column*width
        draw.text((x+width//2, 5), title, fill=ink, font=font, anchor="mt")
        for center, scale in ((32, "1x"), (146, "6x")):
            draw.text((x+center, 23), scale, fill=ink, font=font, anchor="mt")

    for row, (key, name, direction, crop) in enumerate(cases):
        y = top+row*height
        draw.rectangle((0,y,plate.width-1,y+height-2), fill="#d9d6c9")
        draw.text((8,y+38), name, font=font, fill=ink)
        draw.text((8,y+56), direction, font=font, fill=ink)
        for column, assets in enumerate((before, after)):
            x = left+column*width
            with Image.open(assets/key/"idle.png") as sheet:
                offset = 64*directions.index(direction)
                tile = sheet.crop((offset, 0, offset+64, 64)).convert("RGBA")
            plate.paste(tile,(x,y+(height-64)//2),tile)
            head = tile.crop(crop)
            head = head.resize((6*head.width,6*head.height), Image.Resampling.NEAREST)
            plate.paste(head,(x+146-head.width//2,y+(height-head.height)//2),head)
    plate.save(out)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument("--work",type=Path)
    source.add_argument("--before",type=Path,help="compare the old public assets with the current eyes and brim")
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    if args.before:
        compare_heads(args.before, Path("docs/assets"), args.out)
    else:
        compare(args.out,args.work)
