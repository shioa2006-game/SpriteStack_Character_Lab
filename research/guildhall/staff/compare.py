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


def compare_faces(before, after, out, work=None):
    """Pair the same three front views and enlarge identical head windows in both versions."""
    rows = (("mimoza", 16), ("tonbo", 17), ("dora", 10))
    columns = (("S", 0), ("SW", 1), ("SE", 7))
    row_height = 76
    pair_height = row_height*2 + 6
    plate = Image.new("RGB", (535, 34 + len(rows)*pair_height), "#eee9dc")
    draw = ImageDraw.Draw(plate)
    font = ImageFont.load_default(size=11)
    ink = "#36433e"
    draw.text((90, 3), "FULL FIGURE   1x", font=font, fill=ink)
    draw.text((304, 3), "FACE   3x", font=font, fill=ink)
    for column, (direction, _) in enumerate(columns):
        for x in (106+64*column, 326+78*column):
            draw.text((x, 19), direction, anchor="mt", font=font, fill=ink)
    for i, (name, top) in enumerate(rows):
        for revision, label in enumerate(("Before", "Revised")):
            y = 34 + i*pair_height + revision*row_height
            draw.rectangle((0,y,534,y+row_height-1), fill="#d8d2c4")
            draw.line((72,y+63,265,y+63), fill="#a89b89")
            draw.text((6,y+17), name.upper(), font=font, fill=ink)
            draw.text((6,y+34), label, font=font, fill=ink)
            folder = before/name if not revision else (work/name/"idle" if work else after/name)
            with Image.open(folder/"idle.png") as sheet:
                for column, (_, index) in enumerate(columns):
                    tile = sheet.crop((index*64,0,(index+1)*64,64))
                    plate.paste(tile,(74+64*column,y+6),tile)
                    head = tile.crop((21,top,43,top+24)).resize((66,72), Image.Resampling.NEAREST)
                    plate.paste(head,(293+78*column,y+2),head)
    plate.save(out)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets",type=Path,default=Path("docs/assets"))
    parser.add_argument("--work",type=Path)
    parser.add_argument("--before",type=Path,help="previous assets directory for a paired comparison")
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    if args.before:
        compare_faces(args.before,args.assets,args.out,args.work)
    else:
        compare(args.assets,args.out,args.work)
