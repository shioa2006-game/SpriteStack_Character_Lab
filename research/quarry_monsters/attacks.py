"""Five corresponding stages of the two attacks at game scale."""
from pathlib import Path

from PIL import Image,ImageDraw
from monsters.biped import ROOT,read

def render(out):
    rows=[("golem","NW"),("icegolem","NE"),("bat","W"),("bat","NW"),("bat","SE")]
    sheet=Image.new("RGB",(5*72,len(rows)*67))
    draw=ImageDraw.Draw(sheet)
    for row,(name,d) in enumerate(rows):
        folder=ROOT/"docs/assets"/name
        clip=read(folder/"attack.json")["animations"]["attack"]
        cols=(0,2,4,5,7)
        w,h=clip["cell"];ax,ay=clip["anchor"];y=clip["rows"].index(d)*h
        draw.rectangle((0,row*67,sheet.width,row*67+66),fill="#d9e4e7" if name=="icegolem" else "#a7ae9d")
        with Image.open(folder/"attack.png") as atlas:
            for i,col in enumerate(cols):
                x=i*72+36;floor=row*67+55
                draw.ellipse((x-10,floor-1,x+10,floor+2),fill="#879783" if name!="icegolem" else "#aebec4")
                im=atlas.crop((col*w,y,(col+1)*w,y+h))
                sheet.paste(im,(x-ax,floor-ay),im)
    sheet.save(out)

if __name__=="__main__":
    render(Path(__file__).with_name("attacks.png"))
