"""Place both pairs on the chapter 2 snow colours at native cell scale."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw

COLUMNS = ("gard", "rou", "rico", "kinu")
ROWS = ("SW", "NW", "NE", "SE")
DIRECTIONS = ("S", "SW", "W", "NW", "N", "NE", "E", "SE")

def compare(out, work=None):
    sheet = Image.new("RGB", (4*64, 4*60), "#dce7e9")
    draw = ImageDraw.Draw(sheet)
    # A continuous floor within each row. The diagonal shadows share a baseline.
    for y in range(-16, sheet.height, 16):
        for x in range(-32, sheet.width, 32):
            ox = x + (y//16%2)*16
            draw.polygon([(ox,y+8),(ox+16,y),(ox+32,y+8),(ox+16,y+16)],
                         fill=["#d4dfe0","#cddcde","#dce4e2"][(x//32+y//16)%3])
            draw.line((ox+7,y+9,ox+10,y+9), fill="#bdcfd2")
    for row, direction in enumerate(ROWS):
        for col, name in enumerate(COLUMNS):
            path = Path("docs/assets")/name
            if work and name in ("rou","kinu"):
                path = work/name/"idle"
            with Image.open(path/"idle.png") as source:
                x = 64*DIRECTIONS.index(direction)
                frame = source.crop((x,0,x+64,64)).convert("RGBA")
            foot_x, foot_y = col*64+32, row*60+53
            draw.ellipse((foot_x-10,foot_y-3,foot_x+10,foot_y+2),fill="#adbec7")
            sheet.paste(frame,(foot_x-32,foot_y-57),frame)
    sheet.save(out)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--work", type=Path)
    args = parser.parse_args()
    compare(args.out,args.work)
