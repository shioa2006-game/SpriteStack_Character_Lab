"""Make native-pixel review plates and real-time GIFs directly from the delivery sheets."""
import argparse
from dataclasses import replace
from html import escape
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from exporters.guildward.profile import DIRECTIONS, GRID_Z, ROOT, camera, project
from objects.bake import load, pose, render_pose
from spritestack.character import read_json
from .verify import Clip

BG, INK, LINE = "#e9e7de", "#292b38", "#b9b9b1"
PAD, SLOT = 102, 86
FONT = ImageFont.load_default(size=12)
SMALL = ImageFont.load_default(size=10)


def label(im, at, text, small=False):
    ImageDraw.Draw(im).text(at, text, fill=INK, font=SMALL if small else FONT)


def plate(title, row_labels, height=66):
    im = Image.new("RGB", (PAD+8*SLOT+6, 46+height*len(row_labels)), BG)
    label(im,(8,4),title)
    for i,d in enumerate(DIRECTIONS):
        label(im,(PAD+i*SLOT+32,24),d,True)
    for j,name in enumerate(row_labels):
        y = 45+j*height
        ImageDraw.Draw(im).line((7,y,im.width-7,y),fill=LINE)
        label(im,(8,y+height//2-4),name)
    return im


def stamp(im, cut, xy):
    face, offset = cut
    pos = (np.rint(xy).astype(int)+offset).tolist()
    im.paste(face,tuple(pos),face)


def tile(im, origin, d, z, center=(0,0)):
    points = [[center[0]+x,center[1]+y,0] for x,y in [(-7,-7),(7,-7),(7,7),(-7,7)]]
    base = np.rint(project(points,d)+origin).astype(int)
    top = base - [0,z]
    draw = ImageDraw.Draw(im)
    for i in sorted(range(4),key=lambda i:base[[i,(i+1)%4],1].mean()):
        j = (i+1)%4
        draw.polygon([tuple(v) for v in (base[i],base[j],top[j],top[i])], fill="#929ba1",outline="#777f87")
    draw.polygon([tuple(v) for v in top],fill="#c2c9c8",outline="#8c9697")


def support(root):
    crate = Clip(root,"wooden_crate","idle")
    actors = {a:Clip(root,a,"idle") for a in ("rico","gard")}
    im = plate("Flat ground, crate treads and adjacent terrain", ["Flat / Rico","Flat / Gard","1 crate / Rico",
               "1 crate / Gard","2 crates / Rico","2 crates / Gard"],80)
    for j, (count, actor) in enumerate((n,a) for n in range(3) for a in actors):
        for i,d in enumerate(DIRECTIONS):
            origin = np.array([PAD+i*SLOT+38,45+j*80+65])
            # Place a matching-height terrain tile on the far side of the stack.
            candidates = [(14,0),(-14,0),(0,14),(0,-14)]
            far = min(candidates,key=lambda c:(project([*c,0],d)[1],project([*c,0],d)[0]))
            tile(im,origin,d,count*8,far)
            tile(im,origin,d,0)
            for n in range(count):
                stamp(im,crate.trimmed(d),origin-[0,8*n])
            stamp(im,actors[actor].trimmed(d),origin-[0,8*count])
    return im


def film(root, asset, modes):
    clips = {mode:Clip(root,asset,mode) for mode in set(modes)}
    panels, times = [], []
    left = max(48, *(c.anchor[0]+2 for c in clips.values()))
    right = max(48, *(c.cell[0]-c.anchor[0]+2 for c in clips.values()))
    width = left+right
    base = max(72, *(c.anchor[1]+21 for c in clips.values()))
    bottom = max(12, *(c.cell[1]-c.anchor[1]+2 for c in clips.values()))
    for mode in modes:
        c = clips[mode]
        durations = c.layout.get("durations_ms", [1000/c.layout.get("fps", 2)]*c.count)
        for f in range(c.count):
            im = Image.new("RGB",(8*width,base+bottom+17),BG)
            label(im,(6,3),f"{asset}   /   {mode}   /   {f+1} of {c.count}")
            for i,d in enumerate(DIRECTIONS):
                origin = np.array([i*width+left,base])
                if mode == "roll":
                    # Pan with the centre over a floor moving by r * delta-angle.
                    radius = c.meta["rotation"]["rolling_radius_model"]
                    lap = 2*np.pi*radius
                    distance = radius*np.radians(c.layout["angles_deg"][f])
                    for tick in range(-7,14):
                        y = tick*lap/6-distance
                        if abs(y) < 19:
                            a,b = project([[-4,y,0],[4,y,0]],d)+origin
                            ImageDraw.Draw(im).line((*a,*b), fill="#959e9f")
                else:
                    tile(im,origin,d,0)
                if mode == "beam":
                    offsets = sorted((project([0,14*j,0],d) for j in (1,2,3)),key=lambda p:p[1])
                    for p in offsets:
                        stamp(im,c.trimmed(d),origin+p)
                else:
                    stamp(im,c.trimmed(d,f),origin)
                label(im,(i*width+left-7,base+bottom),d,True)
            panels.append(im)
            times.append(durations[f])
    ticks = np.rint(np.cumsum([0,*times])/10).astype(int)
    return panels, (10*np.diff(ticks)).tolist()


def gif(path, panels, times):
    panels[0].save(path,save_all=True,append_images=panels[1:],duration=times,loop=0,disposal=1)


def gait(root, asset):
    c = Clip(root,asset,"walk")
    layout = c.layout
    samples = read_json(root/"evidence"/(asset+".json"))["walk"]["frames"]
    contact = layout["contact"]
    panels = []
    for f,row in enumerate(samples):
        im = Image.new("RGB",(8*96,96),BG)
        label(im,(6,3),f"{asset}   /   planted soles on a moving floor   /   frame {f}")
        for i,d in enumerate(DIRECTIONS):
            o = np.array([i*96+47,63])
            advance = layout["suggested_forward_per_frame_model_units"]
            # Floor marks repeat every cycle; the return from the last key is continuous.
            cycle = c.count*advance
            for n in range(-1,3):
                pos = o+project([0,n*cycle-f*advance,0],d)
                ImageDraw.Draw(im).ellipse(tuple(pos-1)+tuple(pos+1), fill="#989e9e")
            stamp(im,c.trimmed(d,f),o)
            for side,stance in contact["inclusive_stance_cyclic"].items():
                if f in stance:
                    for marker in contact.get("diagonal_pairs",{}).get(side,[contact["sole_markers"][side]]):
                        p = np.rint(o+project(row["points"][marker],d)).astype(int)
                        ImageDraw.Draw(im).point(tuple(p),fill="#bd2848" if side=="L" else "#127d84")
            label(im,(i*96+40,79),d,True)
        panels.append(im)
    ticks = np.rint(np.arange(c.count+1)*100/layout["fps"]).astype(int)
    return panels,(10*np.diff(ticks)).tolist()


def events(root):
    shots = [("rico",i) for i in (4,5,6)]+[("tobi",i) for i in (4,5,6,8)]
    im = plate("Projectile ownership | red ring: release socket | blue cross: last baked point",
               [f"{a}  f{f}" for a,f in shots],88)
    for j,(a,f) in enumerate(shots):
        c = Clip(root,a,"attack")
        e, = c.layout["events"]
        label(im,(8,45+j*88+58),str(sum(c.layout["durations_ms"][:f]))+" ms",True)
        for i,d in enumerate(DIRECTIONS):
            o = np.array([PAD+i*SLOT+42,45+j*88+70])
            stamp(im,c.trimmed(d,f),o)
            if f == e["frame"]:
                draw = ImageDraw.Draw(im)
                p = np.rint(o+project(e["position_model_xyz"],d)).astype(int)
                q = np.rint(o+project(e["handoff_model_xyz"],d)).astype(int)
                draw.ellipse(tuple(p-3)+tuple(p+3),outline="#c42c48")
                draw.line((q[0]-2,q[1],q[0]+2,q[1]),fill="#147ab1")
                draw.line((q[0],q[1]-2,q[0],q[1]+2),fill="#147ab1")
    return im


def pillar(root):
    model = load(ROOT/"objects/stone_pillar")
    clip = model.spec["views"]["topple"]
    src = model.source_grid
    gain = np.array([1,1,8/14])
    shortened = replace(model,source_grid=replace(src, origin=src.origin*gain, spacing=src.spacing*gain))
    view = dict(model.config["view"], camera=camera(model.spec["anchor"]))
    shortened = replace(shortened,config={"view":view})
    rows = ["Posed / 52 deg","Rigid / 52 deg","Posed / 90 deg","Rigid / 90 deg","1 beam","2 beams","3 beams"]
    # Long cardinal beams can reach 80 pixels away from their anchor.
    im = Image.new("RGB",(100+8*166,42+7*86),BG)
    label(im,(6,2),"Pillar handoff | posed Z conversion vs a 24-unit rigid column")
    for j,title in enumerate(rows):
        label(im,(6,66+j*86),title)
    for i,d in enumerate(DIRECTIONS):
        label(im,(100+i*166+77,21),d)
    topple, beam = (Clip(root,"stone_pillar",m) for m in ("topple","beam"))
    for step, (angle, f) in enumerate(((52,6),(90,8))):
        vol, parts, grid, _, _ = pose(shortened,clip,angle)
        scale = np.array([1,1,GRID_Z])
        grid = replace(grid,origin=grid.origin*scale,spacing=grid.spacing*scale)
        short_images = render_pose(shortened,vol,parts,grid)
        for i,d in enumerate(DIRECTIONS):
            x,y = 100+166*i+83,85+step*172
            stamp(im,topple.trimmed(d,f),(x,y))
            stamp(im,(short_images[i],-np.array(model.spec["anchor"])),(x,y+86))
    for n in (1,2,3):
        for i,d in enumerate(DIRECTIONS):
            o = np.array([100+166*i+83,85+(n+3)*86])
            centers = [project([0,14*j,0],d) for j in range(1,n+1)]
            for p in sorted(centers,key=lambda p:p[1]):
                stamp(im,beam.trimmed(d),o+p)
    return im


def build(root, out):
    out.mkdir(parents=True,exist_ok=False)
    assets = read_json(root/"manifest.json")["assets"]
    im = plate("GUILDWARD / gw30     Standing poses at native pixel size", list(assets))
    for j,a in enumerate(assets):
        c = Clip(root,a,"idle")
        for i,d in enumerate(DIRECTIONS):
            stamp(im,c.trimmed(d),(PAD+i*SLOT+40,45+66*j+48))
    im.save(out/"directions.png")
    support(root).save(out/"support.png")
    contrast = plate("24 degrees (upper) and gw30 (lower) | same anchor, native pixels",
                     [p+" / "+a for a in ("rico","gard","wolf","wooden_crate") for p in ("24","30")])
    for j,a in enumerate(("rico","gard","wolf","wooden_crate")):
        for k,src in enumerate((ROOT/"docs/assets",root)):
            c = Clip(src,a,"idle")
            for i,d in enumerate(DIRECTIONS):
                stamp(contrast,c.trimmed(d),(PAD+i*SLOT+40,45+(2*j+k)*66+54))
    contrast.save(out/"projection.png")
    events(root).save(out/"events.png")
    pillar(root).save(out/"pillar.png")
    for a in assets:
        if "walk" in assets[a]["sheets"]:
            gif(out/(a+".gif"),*film(root,a,["idle","breathe","walk","breathe","attack","breathe"]))
            gif(out/(a+"-feet.gif"),*gait(root,a))
    for a,seq in (("boulder",["idle","roll","roll"]),("stone_pillar",["idle","topple","fallen","beam"]),
                  ("treasure_chest",["idle","opening","open"])):
        gif(out/(a+".gif"),*film(root,a,seq))
    media = {"directions.png":"第1便の8方向", "support.png":"平地・木箱・同高の地形",
             "events.png":"射撃・投擲の発動前後　赤丸＝発動点、青十字＝最後の焼込位置",
             "projection.png":"24°とgw30の原寸比較", "pillar.png":"石柱の52°・着地・1～3梁"}
    for a,title in (("rico","リコ"),("gard","ガルド"),("tobi","トビ"),("wolf","雪狼")):
        media[a+".gif"] = title+"の待機・歩行・攻撃・復帰"
        media[a+"-feet.gif"] = title+"の移動床と支持足　赤＝左支持組、青緑＝右支持組"
    media.update({"boulder.gif":"大岩の転動と接地", "stone_pillar.gif":"石柱の転倒と3梁への引継ぎ",
                  "treasure_chest.gif":"宝箱の開動作と終端"})
    html = """<!doctype html><html lang="ja"><meta charset="utf-8"><title>gw30 原寸比較</title>
<style>body{font:16px system-ui;background:#f4f2ec;color:#292b38;margin:24px}
figure{margin:2rem 0}img{display:block;image-rendering:pixelated}figcaption{margin-bottom:.4em}
input:checked~figure img{zoom:2}</style><h1>gw30 第1便の原寸比較</h1>
<label for="z">最近傍2倍</label> <input type="checkbox" id="z">"""
    for name,title in media.items():
        html += f'<figure><figcaption>{escape(title)}</figcaption><img alt="{escape(title)}" src="{name}"></figure>'
    (out/"index.html").write_bytes((html+"</html>\n").encode("utf-8"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--out",type=Path,required=True)
    args = p.parse_args()
    build(args.root,args.out)
