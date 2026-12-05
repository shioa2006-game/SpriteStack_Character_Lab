"""Render the delivered cells at their original density for a quick cross-lot review."""
from pathlib import Path
from PIL import Image, ImageDraw
from research.gw30.verify import Clip
from exporters.guildward.v1.order import ASSETS,BATCHES,clips
from exporters.guildward.profile import DIRECTIONS


def plate(out,items):
    rows=[]
    for folder,name,mode in items:
        c=Clip(folder,name,mode)
        seq=range(c.count) if c.moving else range(8)
        row=Image.new("RGB",(max(720,135+(c.cell[0]+2)*len(seq)),max(32,c.cell[1]+3)),"#cfc7b4")
        ImageDraw.Draw(row).text((4,5),name+" / "+mode,fill="#342f31")
        for i in seq:
            im=c.frame("SW",i) if c.moving else c.frame(list(DIRECTIONS)[i])
            row.paste(im,(135+(c.cell[0]+2)*i,1),im)
        rows.append(row)
    panel=Image.new("RGB",(max(r.width for r in rows),sum(r.height for r in rows)),"#cfc7b4")
    y=0
    for row in rows:
        panel.paste(row,(0,y)); y+=row.height
    panel.save(out)


def build(root,out):
    out.mkdir(parents=True,exist_ok=True)
    for b,batch in enumerate(BATCHES,1):
        still=[]
        motions=[]
        for name,a in ASSETS.items():
            if a["batch"]!=b:continue
            for m in clips(a):
                (motions if m in a["motions"] else still).append((root/batch,name,m))
        for label,items in (("states",still),("motion",motions)):
            if items:plate(out/(batch+"-"+label+".png"),items)
