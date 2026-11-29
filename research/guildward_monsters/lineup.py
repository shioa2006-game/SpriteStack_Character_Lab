"""Native diagonal comparison with one floor line and the published camera scale."""
import argparse
import json
from pathlib import Path
from PIL import Image,ImageDraw

def lineup(out, work=None):
    names = ("gard","goblin","raider","archer","snowgob")
    sheet = Image.new("RGB",(len(names)*56,4*57))
    draw = ImageDraw.Draw(sheet)
    for row, direction in enumerate((1,3,5,7)):
        for col,name in enumerate(names):
            slot = col*56
            top = row*57
            snow = name=="snowgob"
            draw.rectangle((slot,top,slot+55,top+56),fill="#d4dfe0" if snow else "#a6ae98")
            for y in range(0,57,12):
                draw.line((slot,top+y,slot+55,top+y),fill="#cddcde" if snow else "#99a58e")
            draw.ellipse((slot+18,top+48,slot+37,top+52),fill="#adbfc7" if snow else "#89957f")
            folder = work/name/"idle" if work and name!="gard" else Path("docs/assets")/name
            with Image.open(folder/"idle.png") as im:
                tile = im.crop((direction*64,0,(direction+1)*64,64)).convert("RGBA")
            sheet.paste(tile,(slot+28-32,top+50-57),tile)
    sheet.save(out)

def strikes(out):
    """Two rear club trajectories and the archer's nock, aim and release, at 1x."""
    rows = [("goblin","NW"),("goblin","NE"),("archer","NW"),("archer","SW"),("archer","N")]
    sheet = Image.new("RGB",(350,len(rows)*66),"#a6ae98")
    draw = ImageDraw.Draw(sheet)
    for row,(name,direction) in enumerate(rows):
        assets = Path("docs/assets")/name
        anim = json.loads((assets/"attack.json").read_bytes())["animations"]["attack"]
        w,h = anim["cell"]
        ax,ay = anim["anchor"]
        y = h*anim["rows"].index(direction)
        with Image.open(assets/"attack.png") as im:
            cols = [0,2,4,5,7] if name=="goblin" else [1,2,4,5,7]
            for col,f in enumerate(cols):
                floor = row*66+56
                x = col*70+35
                draw.line((x-34,floor+1,x+34,floor+1),fill="#97a38c")
                tile = im.crop((f*w,y,(f+1)*w,y+h)).convert("RGBA")
                sheet.paste(tile,(x-ax,floor-ay),tile)
    sheet.save(out)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--work",type=Path)
    p.add_argument("--strikes",action="store_true")
    args=p.parse_args()
    if args.strikes:
        strikes(args.out)
    else:
        lineup(args.out,args.work)
