"""Bake a continuous wing surface through the standard Character Lab ray renderer."""
import argparse
import hashlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

from monsters.bat.build_model import GRID, HERE, NAMES, NEUTRAL, RIG, build
from monsters.biped import ROOT, read, write
from objects.bake import DIRECTIONS
from research.verify_character import components
from spritestack.bake import require_margin
from spritestack.render import Renderer, normals

def bake(out, animated=False):
    out.mkdir(parents=True,exist_ok=False)
    view=read(ROOT/"characters/gard/character.json")["view"]
    palette=[[(0,0,0)]*3]+[[tuple(bytes.fromhex(c)) for c in tones] for tones in RIG["palette"].values()]
    renderer=Renderer(SimpleNamespace(config={"view":view},palette=np.array(palette,dtype=np.uint8),
                                      shade_groups=np.arange(len(palette))))
    meta=dict(version=3,camera=view["camera"],neutral={},animations={},
              altitude={"body_center_z":RIG["altitude"],"included_in_pixels":True,"anchor":"floor below resting body"})
    clips={"idle":{"keys":[NEUTRAL]}}
    if animated:
        clips.update(read(HERE/"motions.json"))
    cache={}
    tracks={}
    stats={}
    eye=1+list(RIG["palette"]).index("eyes")
    membranes=[1+list(RIG["palette"]).index(n) for n in ("membrane","web")]
    for mode,clip in clips.items():
        keys=clip["keys"]
        single=mode=="idle"
        cell=80 if mode=="attack" else 64
        sheet=Image.new("RGBA",(cell*(8 if single else len(keys)),cell*(1 if single else 8)))
        tracks[mode]=[]
        stats[mode]=[]
        for f,key in enumerate(keys):
            token=tuple(key),cell
            if token not in cache:
                m,p,joints=build(key)
                if not np.array_equal(m>0,p>0): raise ValueError("parts/materials mismatch")
                pieces=components(p>0)
                if len(pieces)>1: raise ValueError(f"{mode} F{f+1}: {pieces[1].sum()} detached voxels")
                if single:
                    np.savez_compressed(out/"model.npz",slices=m,parts=p)
                surface=normals(m,GRID)
                frames=[]; seen={}
                for d,yaw in DIRECTIONS.items():
                    frame,mat,part=renderer.render(m,p,GRID,yaw,cell,view["posed_rays"],surface)
                    require_margin(frame,f"{mode}/{d}/{f}")
                    frames.append(frame)
                    seen[d]=dict(eyes=int((mat==eye).sum()),membrane=int(np.isin(mat,membranes).sum()),
                                 head=int((part==NAMES.index("head")+1).sum()))
                z,y,x=np.where(p>0)
                if any(a.min()==0 or a.max()==limit-1 for a,limit in zip((z,y,x),GRID.shape)):
                    raise ValueError("flight volume clips a wing")
                cache[token]=frames,{n:v.tolist() for n,v in joints.items()},dict(seen=seen,
                    lowest_z=float(GRID.origin[2]+z.min()*GRID.spacing[2]))
            frames,markers,measure=cache[token]
            tracks[mode].append(markers); stats[mode].append(measure)
            for i,tile in enumerate(frames):
                sheet.paste(tile,((i if single else f)*cell,(0 if single else i)*cell))
        sheet.save(out/(mode+".png"))
        layout=dict(cell=[cell,cell],anchor=renderer.anchor(cell),rgba_sha256=hashlib.sha256(sheet.tobytes()).hexdigest())
        if single:
            meta["neutral"]=dict(layout,directions=list(DIRECTIONS),layout="1 row, 8 columns")
        else:
            layout.update({k:v for k,v in clip.items() if k!="keys"})
            layout.update(rows=list(DIRECTIONS),columns=len(keys),loop=mode!="attack")
            meta["animations"][mode]=layout
    write(out/"metadata.json",meta);write(out/"joints.json",tracks);write(out/"measurements.json",stats)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--animated",action="store_true")
    a=p.parse_args();bake(a.out,a.animated)
