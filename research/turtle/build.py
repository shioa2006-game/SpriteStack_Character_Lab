"""Review both resting states, then bake and verify the turtle's six motion clips."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

from monsters.biped import ROOT, read, write
from monsters.turtle.build_model import HERE, SPEC, pose
from objects.bake import DIRECTIONS
from research.adventurers.turntable import export as turntable
from research.export_loops import export
from research.verify_character import components
from spritestack.bake import require_margin
from spritestack.render import Renderer, normals

CELL=SPEC["cell"]
VIEW=read(ROOT/"characters/gard/character.json")["view"]
COLORS=[[(0,0,0)]*3]+[[tuple(bytes.fromhex(c)) for c in ramp] for ramp in SPEC["palette"].values()]
RENDERER=Renderer(SimpleNamespace(config={"view":VIEW},palette=np.uint8(COLORS),shade_groups=np.arange(len(COLORS))))


def render(key):
    skin,joints=pose(key)
    m,p,grid=skin.materials,skin.parts,skin.grid
    assert np.array_equal(m>0,p>0) and len(components(p>0))==1, ("topology",key)
    coords=np.argwhere(p>0)[:,::-1]
    assert (coords.min(axis=0)>0).all() and (coords.max(axis=0)<grid.size_xyz-1).all()
    low=coords[:,2].min()
    floors={n:float(grid.origin[2]+np.where(p==i)[0].min()*.5) for n,i in skin.owners.items()}
    stats=dict(bounds=[(grid.origin+coords.min(axis=0)*.5).tolist(),
                       (grid.origin+(coords.max(axis=0)+1)*.5).tolist()],
               floor=floors,contact={n:int((p[low]==i).sum()) for n,i in skin.owners.items()},seen={})
    assert stats["bounds"][0][2]==0
    surface=normals(m,grid)
    frames=[]
    for d,yaw in DIRECTIONS.items():
        tile,mat,parts=RENDERER.render(m,p,grid,yaw,CELL,VIEW["posed_rays"],surface)
        require_margin(tile,d)
        stats["seen"][d]={n:int((parts==i).sum()) for n,i in skin.owners.items()}
        stats["seen"][d].update({n:int((mat==i).sum()) for n,i in skin.colors.items()})
        frames.append(tile)
    return frames,joints,stats


def layout(sheet):
    return dict(cell=[CELL,CELL],anchor=RENDERER.anchor(CELL),
                rgba_sha256=hashlib.sha256(sheet.tobytes()).hexdigest())


def stills(work):
    for name,key in SPEC["states"].items():
        folder=work/name
        folder.mkdir(parents=True,exist_ok=False)
        frames,joints,stats=render(key)
        sheet=Image.new("RGBA",(8*CELL,CELL))
        for i,tile in enumerate(frames):
            sheet.paste(tile,(i*CELL,0))
        sheet.save(folder/"idle.png")
        write(folder/"metadata.json",dict(version=3,camera=VIEW["camera"],animations={},
            neutral=dict(layout(sheet),directions=list(DIRECTIONS),layout="1 row, 8 columns")))
        write(folder/"joints.json",joints)
        write(folder/"measurements.json",stats)
        turntable(folder)
        if name=="idle":
            skin,_=pose(key)
            np.savez_compressed(folder/"model.npz",slices=skin.materials,parts=skin.parts,origin=skin.grid.origin)
        print(name,stats["bounds"],stats["contact"],flush=True)


def animate(work):
    out=work/"all"
    out.mkdir(parents=True,exist_ok=False)
    clips=read(HERE/"motions.json")
    meta=read(work/"idle/metadata.json")
    cache={}
    tracks={"rest":[read(work/"idle/joints.json")]}
    measures={}
    for state,key in SPEC["states"].items():
        folder=work/state
        with Image.open(folder/"idle.png") as s:
            tiles=[s.crop((i*CELL,0,(i+1)*CELL,CELL)) for i in range(8)]
        cache[json.dumps(key,sort_keys=True)]=tiles,read(folder/"joints.json"),read(folder/"measurements.json")
    for mode,clip in clips.items():
        keys=clip["keys"]
        sheet=Image.new("RGBA",(len(keys)*CELL,8*CELL))
        tracks[mode],measures[mode]=[],[]
        for f,key in enumerate(keys):
            token=json.dumps(key,sort_keys=True)
            if token not in cache:
                cache[token]=render(key)
            frames,joints,stats=cache[token]
            for i,tile in enumerate(frames):
                sheet.paste(tile,(f*CELL,i*CELL))
            tracks[mode].append(joints)
            measures[mode].append(stats)
        sheet.save(out/(mode+".png"))
        info={k:v for k,v in clip.items() if k not in ("keys","event")}
        info.update(layout(sheet),rows=list(DIRECTIONS),columns=len(keys))
        if "event" in clip:
            event=clip["event"]
            f=event["frame"]
            info["events"]=[dict(event,time_ms=sum(info["durations_ms"][:f]),
                position_model_xyz=tracks[mode][f][event["marker"]],direction_model_xyz=[0,0,-1],
                direction_by_row={d:[0,0,-1] for d in DIRECTIONS})]
        meta["animations"][mode]=info
        print(mode,len(keys),flush=True)
    write(out/"metadata.json",meta)
    write(out/"joints.json",tracks)
    write(out/"measurements.json",measures)
    shutil.copyfile(work/"idle/idle.png",out/"idle.png")
    assets=work/"assets"
    export(work/"idle",out,assets)
    shutil.copyfile(work/"idle/idle.gif",assets/"idle.gif")
    for old,new in (("idle.png","overturned.png"),("idle.gif","overturned.gif"),("metadata.json","overturned.json")):
        shutil.copyfile(work/"overturned"/old,assets/new)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=["still","motion","publish"])
    p.add_argument("work",type=Path)
    a=p.parse_args()
    if a.stage=="still":
        stills(a.work)
    elif a.stage=="motion":
        animate(a.work)
    else:
        from research.turtle.verify import verify
        verify(a.work,a.work/"assets")
        dest=ROOT/"docs/assets/turtle"
        shutil.copytree(a.work/"assets",dest,dirs_exist_ok=True)
        shutil.copyfile(a.work/"idle/model.npz",HERE/"model.npz")
        verify(a.work,dest)


if __name__=="__main__":
    main()
