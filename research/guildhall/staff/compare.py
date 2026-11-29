"""Make the native-scale compass plate from neutral sheets with a common floor anchor."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def compare(assets, out, work=None):
    directions = ("S", "SW", "W", "NW", "N", "NE", "E", "SE")
    names = ("mimoza", "dora", "tonbo", "nagi", "gard")
    left, top, step = 62, 20, 67
    image = Image.new("RGB", (left + 8*64 + 5, top + step*len(names)), "#eee9dc")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=10)
    for i, direction in enumerate(directions):
        draw.text((left+i*64+32, 6), direction, anchor="mt", font=font, fill="#3c4543")
    for i, name in enumerate(names):
        y = top + i*step
        draw.rectangle((0,y,image.width,y+63), fill="#d2caba" if i%2==0 else "#dcd5c8")
        draw.rectangle((0,y+57,image.width,y+63), fill="#b9afa2")
        draw.line((0,y+57,image.width,y+57), fill="#998d80")
        draw.text((6,y+30),name.upper(),font=font,fill="#3c4543")
        path = work/name/"idle" if work and name in names[:3] else assets/name
        with Image.open(path/"idle.png") as row:
            image.paste(row,(left,y),row.getchannel("A"))
    image.save(out)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets",type=Path,default=Path("docs/assets"))
    parser.add_argument("--work",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    compare(args.assets,args.out,args.work)
