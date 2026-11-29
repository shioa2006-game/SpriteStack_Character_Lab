"""Pose the authored solids, render via the Lab camera, then package the review bakes."""
import argparse
import hashlib
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

from monsters.biped import ROOT, read, write
from objects.bake import DIRECTIONS
from research.adventurers.turntable import export as turntable
from research.export_loops import export
from research.verify_character import components
from spritestack.bake import require_margin
from spritestack.render import Renderer, normals

IDS = ("slime", "wisp", "wolf")


def bake(name, out, animated):
    folder = ROOT/"monsters"/name
    spec = read(folder/"model.json")
    clips = {"idle": {"keys": [spec["neutral"]]}}
    if animated:
        clips.update(read(folder/"motions.json"))
    build = import_module(f"monsters.{name}.build_model").build
    view = read(ROOT/"characters/gard/character.json")["view"]
    colors = [[(0,0,0)]*3]+[[tuple(bytes.fromhex(c)) for c in tones] for tones in spec["palette"].values()]
    renderer = Renderer(SimpleNamespace(config={"view":view},palette=np.uint8(colors),
                                        shade_groups=np.arange(len(colors))))
    out.mkdir(parents=True,exist_ok=False)
    metadata = dict(version=3, camera=view["camera"], animations={})
    if "altitude" in spec:
        metadata["altitude"] = spec["altitude"]
    cached, tracks, stats = {}, {}, {}
    for mode, clip in clips.items():
        keys = clip["keys"]
        single = mode=="idle"
        cell = clip.get("cell",spec.get("cell",64))
        sheet = Image.new("RGBA",(cell*(8 if single else len(keys)),cell*(1 if single else 8)))
        tracks[mode],stats[mode] = [],[]
        for f,key in enumerate(keys):
            tag = tuple(key),cell
            if tag not in cached:
                skin,joints = build(spec,key)
                grid,m,p = skin.grid,skin.materials,skin.parts
                if not np.array_equal(m>0,p>0) or len(components(p>0))!=1:
                    raise ValueError(f"{name}/{mode}/{f}: disconnected surface")
                xyz = np.argwhere(p>0)[:,::-1]
                a,b = xyz.min(axis=0),xyz.max(axis=0)
                if (a<1).any() or (b+1>=grid.size_xyz).any():
                    raise ValueError(f"{name}/{mode}/{f}: voxel bounds {a} {b}")
                measure = dict(low=(grid.origin+a*grid.spacing).tolist(),
                               high=(grid.origin+(b+1)*grid.spacing).tolist(),seen={})
                if single:
                    np.savez_compressed(out/"model.npz",slices=m,parts=p)
                surface = normals(m,grid)
                frames = []
                for d,yaw in DIRECTIONS.items():
                    frame,mat,parts = renderer.render(m,p,grid,yaw,cell,view["posed_rays"],surface)
                    require_margin(frame,f"{name}/{mode}/{f}/{d}")
                    measure["seen"][d] = {n:int((mat==i).sum()) for n,i in skin.colors.items()}
                    measure["seen"][d].update({"part_"+n:int((parts==i).sum()) for n,i in skin.owners.items()})
                    frames.append(frame)
                cached[tag] = frames,joints,measure
            frames,joints,measure = cached[tag]
            tracks[mode].append(joints)
            stats[mode].append(measure)
            for row,frame in enumerate(frames):
                sheet.paste(frame,(cell*(row if single else f),cell*(0 if single else row)))
        sheet.save(out/(mode+".png"))
        layout = dict(cell=[cell,cell],anchor=renderer.anchor(cell),
                      rgba_sha256=hashlib.sha256(sheet.tobytes()).hexdigest())
        if single:
            metadata["neutral"] = dict(layout,layout="1 row, 8 columns",directions=list(DIRECTIONS))
            tracks["rest"] = tracks["idle"]
        else:
            layout.update({k:v for k,v in clip.items() if k not in ("keys","cell","event")})
            layout.update(rows=list(DIRECTIONS),columns=len(keys),loop=mode!="attack")
            if "event" in clip:
                event = clip["event"].copy()
                index = event["frame"]
                event.update(time_ms=sum(clip["durations_ms"][:index]),
                             position_model_xyz=tracks[mode][index][event["marker"]],
                             direction_model_xyz=[0,1,0],
                             direction_by_row={d:[float(np.sin(np.radians(y))),float(np.cos(np.radians(y))),0]
                                               for d,y in DIRECTIONS.items()})
                layout["events"] = [event]
            metadata["animations"][mode] = layout
        print(name,mode,sheet.size,flush=True)
    write(out/"metadata.json",metadata)
    write(out/"joints.json",tracks)
    write(out/"measurements.json",stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=["still","motion","publish"])
    parser.add_argument("work",type=Path)
    parser.add_argument("--ids",choices=IDS,nargs="+",default=IDS)
    args = parser.parse_args()
    for name in args.ids:
        work = args.work/name
        if args.stage=="still":
            bake(name,work/"idle",False)
        elif args.stage=="motion":
            bake(name,work/"all",True)
            export(work/"idle",work/"all",work/"assets")
            turntable(work/"assets")
        else:
            import shutil
            from research.lake_monsters.verify import verify
            verify(name,work,work/"assets")
            dest = ROOT/"docs/assets"/name
            shutil.copytree(work/"assets",dest,dirs_exist_ok=True)
            shutil.copyfile(work/"idle/model.npz",ROOT/"monsters"/name/"model.npz")
            verify(name,work,dest)


if __name__=="__main__":
    main()
