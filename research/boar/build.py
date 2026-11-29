"""Bake the two coats with one pose table and the standard Lab renderer and packager."""
import argparse
import hashlib
import json
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

from monsters.biped import ROOT, read, write
from monsters.boar.build_model import HERE, SPEC, pose
from objects.bake import DIRECTIONS
from research.adventurers.turntable import export as turntable
from research.export_loops import export
from research.verify_character import components
from spritestack.bake import require_margin
from spritestack.render import Renderer, normals

CELL = SPEC["cell"]
VIEW = read(ROOT/"characters/gard/character.json")["view"]
COLORS = [[(0,0,0)]*3] + [[tuple(bytes.fromhex(c)) for c in ramp] for ramp in SPEC["palette"].values()]
CAMERA = Renderer(SimpleNamespace(config={"view":VIEW}, palette=np.uint8(COLORS),
                                  shade_groups=np.arange(len(COLORS))))


def digest(image):
    return hashlib.sha256(image.tobytes()).hexdigest()


def render(args):
    variant, key, target = args
    skin, joints = pose(key, SPEC["appearances"][variant]=="frost")
    m, p, grid = skin.materials, skin.parts, skin.grid
    occupied = np.argwhere(p>0)[:,::-1]
    a, b = occupied.min(0), occupied.max(0)+1
    assert np.all(a>0) and np.all(b<grid.size_xyz) and np.array_equal(m!=0,p!=0), (variant,key)
    assert len(components(p>0))==1, ("disconnected",variant,key)
    stats = dict(low=(grid.origin+a*grid.spacing).tolist(), high=(grid.origin+b*grid.spacing).tolist(), seen={})
    assert stats["low"][2]==0, (key,stats)
    sheet = Image.new("RGBA",(8*CELL,CELL))
    surface = normals(m,grid)
    for i,(d,yaw) in enumerate(DIRECTIONS.items()):
        tile, mat, ids = CAMERA.render(m,p,grid,yaw,CELL,VIEW["posed_rays"],surface)
        require_margin(tile,f"{variant}/{key}/{d}")
        stats["seen"][d] = {k:int((ids==n).sum()) for k,n in skin.owners.items()}
        stats["seen"][d]["nostril"] = int((mat==skin.colors["nostril"]).sum())
        sheet.paste(tile,(i*CELL,0))
    target.mkdir(parents=True,exist_ok=True)
    sheet.save(target/"idle.png")
    write(target/"joints.json",joints)
    write(target/"measurements.json",stats)
    if not key:
        np.savez_compressed(target/"model.npz",slices=m,parts=p)
        write(target/"metadata.json",dict(version=3,camera=VIEW["camera"],animations={},
            neutral=dict(cell=[CELL,CELL],anchor=CAMERA.anchor(CELL),directions=list(DIRECTIONS),
                         layout="1 row, 8 columns",rgba_sha256=digest(sheet))))
        turntable(target)


def token(key):
    return hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()[:20] if key else "idle"


def keyframes(clip, poses):
    return [poses[key] if isinstance(key,str) else key for key in clip["keys"]]


def assemble(work, variant, clips, poses):
    base=work/variant
    out=base/"all"
    out.mkdir(exist_ok=True)
    meta=read(base/"idle/metadata.json")
    tracks={"rest":[read(base/"idle/joints.json")]}
    shutil.copyfile(base/"idle/idle.png",out/"idle.png")
    for mode,clip in clips.items():
        keys=keyframes(clip,poses)
        layout={k:v for k,v in clip.items() if k not in ("keys","event")}
        sheet=Image.new("RGBA",(CELL*len(keys),CELL*8))
        tracks[mode]=[]
        for frame,key in enumerate(keys):
            folder=base/token(key)
            with Image.open(folder/"idle.png") as strip:
                for row in range(8):
                    tile=strip.crop((row*CELL,0,(row+1)*CELL,CELL))
                    sheet.paste(tile,(frame*CELL,row*CELL))
            tracks[mode].append(read(folder/"joints.json"))
        sheet.save(out/(mode+".png"))
        layout.update(cell=[CELL,CELL],anchor=CAMERA.anchor(CELL),columns=len(keys),
                      rows=list(DIRECTIONS),rgba_sha256=digest(sheet))
        times=layout.get("durations_ms") or [1000/layout["fps"]]*len(keys)
        layout["duration_ms"]=round(sum(times))
        if "event" in clip:
            event=clip["event"]
            f=event["frame"]
            marker=event["marker"]
            pos=np.array(tracks[mode][f][marker])
            vector=pos-tracks[mode][f-1][marker] if event["name"]=="tusk_impact" else np.array([0.,1.,0.])
            vector/=np.linalg.norm(vector)
            rows={}
            for d,yaw in DIRECTIONS.items():
                c,s=np.cos(np.radians(yaw)),np.sin(np.radians(yaw))
                x,y,z=vector
                rows[d]=[x*c+y*s,y*c-x*s,z]
            layout["events"]=[dict(event,time_ms=round(sum(times[:f])),position_model_xyz=pos.tolist(),
                direction_model_xyz=vector.tolist(),direction_by_row=rows)]
        meta["animations"][mode]=layout
    write(out/"joints.json",tracks)
    write(out/"metadata.json",meta)
    export(base/"idle",out,base/"assets")
    shutil.copyfile(base/"idle/idle.gif",base/"assets/idle.gif")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=["still","motion","publish"])
    parser.add_argument("work",type=Path)
    parser.add_argument("--jobs",type=int,default=4)
    args=parser.parse_args()
    variants=SPEC["appearances"]
    if args.stage=="publish":
        from research.boar.verify import verify, verify_delivery
        verify(args.work)
        for variant in variants:
            base=args.work/variant
            shutil.copytree(base/"assets",ROOT/"docs/assets"/variant,dirs_exist_ok=True)
            shutil.copyfile(base/"idle/model.npz",HERE/(variant+".npz"))
        verify_delivery(args.work)
        return
    if args.stage=="still":
        tasks=[(v,{},args.work/v/"idle") for v in variants]
    else:
        table=read(HERE/"motions.json")
        clips,poses=table["clips"],table["poses"]
        keys={token(k):k for clip in clips.values() for k in keyframes(clip,poses) if k}
        tasks=[(v,k,args.work/v/t) for v in variants for t,k in keys.items()]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for n,_ in enumerate(pool.map(render,tasks),1):
            if n%10==0 or n==len(tasks):
                print(f"Rendered {n}/{len(tasks)} poses in eight directions",flush=True)
    if args.stage=="motion":
        for v in variants:
            assemble(args.work,v,clips,poses)


if __name__=="__main__":
    main()
