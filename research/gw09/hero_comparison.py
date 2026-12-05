"""Compare reprojected silhouettes with nearest-neighbour 85% display at a common anchor."""
from pathlib import Path
from PIL import Image,ImageDraw
from .calibrate import tile
from exporters.guildward.profile import ROOT,DIRECTIONS


def compare(formal,extra,out):
    canvas=Image.new("RGB",(690,5*3*2*62),"#d7cebc")
    draw=ImageDraw.Draw(canvas)
    for a,name in enumerate(("rico","gard","sena","tobi","nagi")):
        previous=ROOT/"guildward-lab/gw30"/name
        if not previous.exists():
            previous=extra/name
        for m,(mode,frame) in enumerate((("idle",0),("walk",2),("attack",5))):
            for r,folder in enumerate((previous,formal/name)):
                y=(a*6+2*m+r)*62
                draw.text((1,y+2),name+" "+mode,fill="#342f31")
                draw.text((1,y+15),"display 85%" if r==0 else "baked 85%",fill="#342f31")
                for d in range(8):
                    im,(x0,y0)=tile(folder,mode,d,frame,demo=r==0)
                    canvas.paste(im,(116+72*d-x0,y+47-y0),im)
    canvas.save(out)


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("formal","extra","out"):p.add_argument(k,type=Path)
    a=p.parse_args()
    compare(a.formal,a.extra,a.out)
