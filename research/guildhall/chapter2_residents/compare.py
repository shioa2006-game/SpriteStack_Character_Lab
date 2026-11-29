"""Draw the six neutral turntables and paired comparisons without scaling any cel."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from research.guildhall.residents.build import CHAPTER_TWO

DIRS = ("S", "SW", "W", "NW", "N", "NE", "E", "SE")
NAMES = {"fisher": "Gohei", "kid": "Peck", "miner": "Bolo", "elder": "Yoshino",
         "turu": "Tsuru"}
FONT = ImageFont.load_default(size=11)
INK = "#353c40"


def plates(out, work=None):
    def sprite(key):
        folder = work/key/"idle" if work and key in CHAPTER_TWO else Path("docs/assets")/key
        with Image.open(folder/"idle.png") as image:
            return image.convert("RGBA")

    out.mkdir(parents=True, exist_ok=True)
    left = 64
    plate = Image.new("RGB", (left+8*64, 20+6*64), "#ebe7dd")
    draw = ImageDraw.Draw(plate)
    for col, direction in enumerate(DIRS):
        draw.text((left+32+64*col, 4), direction, anchor="mt", font=FONT, fill=INK)
    for row, key in enumerate(CHAPTER_TWO):
        y = 20 + row*64
        draw.rectangle((0,y,plate.width,y+63),fill=("#ddd8cd", "#e4dfd4")[row%2])
        draw.line((left,y+57,plate.width,y+57), fill="#bfb5a8")
        draw.text((8,y+34), NAMES.get(key,key.title()), font=FONT, fill=INK)
        sheet = sprite(key)
        plate.paste(sheet, (left,y), sheet)
    plate.save(out/"compass.png")

    rows = [
        ("Snow / family", "#e6edf1", [("hans","SW"),("fisher","SW"),("mitsu","SW"),("kid","SW")]),
        ("Ice / brim", "#bcd9e4", [("hans","W"),("fisher","W"),("fisher","E"),("hans","E")]),
        ("Village / shawl", "#d4d3c8", [("elder","NW"),("hiba","NW"),("elder","N"),("hiba","N")]),
        ("Home / greeting", "#dfd7c9", [("turu","S"),("otane","S"),("turu","SE"),("otane","SE")]),
        ("Hall / coat", "#aa8158", [("tonbo","S"),("hanzo","S"),("tonbo","W"),("hanzo","W")]),
        ("Quarry / stance", "#bcb8af", [("miner","SW"),("dan","SW"),("miner","W"),("dan","SE")]),
    ]
    plate = Image.new("RGB",(95+4*78,len(rows)*80),"#f3f0e8")
    draw = ImageDraw.Draw(plate)
    for row, (label, color, poses) in enumerate(rows):
        y = row*80
        draw.rectangle((0,y,plate.width,y+63), fill=color)
        draw.text((7,y+34),label,font=FONT,fill=INK)
        for col, (key, direction) in enumerate(poses):
            x = 96+col*78
            start = DIRS.index(direction)*64
            tile = sprite(key).crop((start,0,start+64,64))
            plate.paste(tile,(x,y),tile)
            draw.text((x+32,y+65), f"{NAMES.get(key,key.title())} {direction}", anchor="mt",font=FONT,fill=INK)
    plate.save(out/"families.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--work",type=Path)
    args = parser.parse_args()
    plates(args.out, args.work)
