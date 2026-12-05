"""Specialized creature rigs keep their authored keys, locomotion and state clocks."""
import json
from importlib import import_module
from types import SimpleNamespace

import numpy as np

from spritestack.character import read_json
from ..profile import ROOT
from ..sheets import render
from ..sources import static
from .actors import bounds, coords, source_meta


def creature(asset, modes):
    base = "boar" if asset == "boarbare" else asset
    module = import_module(f"monsters.{base}.build_model")
    folder = ROOT/"monsters"/base
    table = read_json(folder/"motions.json")
    if base == "bat":
        spec = module.RIG
        states = {"idle":module.NEUTRAL}
        def pose(key):
            m,p,j = module.build(key)
            return SimpleNamespace(materials=m,parts=p,grid=module.GRID,
                owners={n:i+1 for i,n in enumerate(module.NAMES)}),j
    elif base == "boar":
        spec = module.SPEC
        states = {"idle":{}}
        def pose(key):
            return module.pose(key, asset=="boar")
    elif base == "turtle":
        spec = module.SPEC
        states = spec["states"]
        pose = module.pose
    else:
        spec = read_json(folder/"model.json")
        states = {"idle":spec["neutral"]}
        def pose(key):
            return module.build(spec,key)
    palette = [[(0,0,0)]*3]+[[tuple(bytes.fromhex(c)) for c in row] for row in spec["palette"].values()]
    model = SimpleNamespace(config={"view":{"outline_rgb":[37,29,41]}},palette=np.uint8(palette),
                            shade_groups=np.arange(len(palette)))
    model.config["view"]["outline_rgb"] = read_json(ROOT/"characters/gard/character.json")["view"]["outline_rgb"]
    cache = {}
    for mode in modes:
        single = mode in states
        keys = [states[mode]] if single else table.get("clips",table)[mode]["keys"]
        meta = static() if single else source_meta(asset,mode)
        layout = meta["neutral"] if single else meta["animations"][mode]
        frames, tracks, contacts, boxes = [], [], [], []
        for key in keys:
            if isinstance(key,str):
                key = table["poses"][key]
            token = json.dumps(key,sort_keys=True)
            if token not in cache:
                skin,joints = pose(key)
                m,p,g = skin.materials,skin.parts,skin.grid
                joints = {n:coords(v) for n,v in joints.items()}
                if base in ("bat","slime"):
                    mask = (m == list(spec["palette"]).index("tooth")+1) if base=="bat" else (p==skin.owners["gel"])
                    voxels = np.argwhere(mask)[:,::-1]
                    front = voxels[voxels[:,1]==voxels[:,1].max()]
                    center = front.mean(axis=0)
                    # A bite contacts an actual fang; the midpoint can lie in the open mouth.
                    tip = front[np.linalg.norm(front-center,axis=1).argmin()] if base=="bat" else center
                    joints["mouth_front" if base=="bat" else "front_surface"] = coords(g.origin+(tip+.5)*g.spacing)
                box = bounds(p,g,1)
                floor = np.where(p>0)[0].min()
                touching = [n for n,i in skin.owners.items() if (p[floor]==i).any() and box[0][2]==0]
                cache[token] = render(model,m,p,g,{}, {})[0],joints,touching,box
            imgs,points,contact,box = cache[token]
            frames.append(imgs)
            tracks.append({n:v for n,v in points.items() if not n.endswith("_normal")})
            contacts.append(contact)
            boxes.append(box)
        layout.update(points_xyz_by_frame=tracks,ground_parts_by_frame=contacts,bounds_xyz_by_frame=boxes)
        if base=="turtle":
            layout["directions_by_frame"]=[{"jaw_normal":cache[json.dumps(k,sort_keys=True)][1]["jaw_normal"]}
                                           for k in keys]
        meta["placement"] = dict(occupied_tiles=[[0,0]],origin="ground below body")
        if base in ("bat","wisp"):
            meta["altitude"] = source_meta(asset,"idle")["altitude"]
        if mode == "attack" and base in ("bat","slime"):
            name,marker = ("bite","mouth_front") if base=="bat" else ("ram","front_surface")
            vector = np.subtract(tracks[4][marker],tracks[3][marker])
            layout["events"]=[dict(name=name,marker=marker,frame=4,time_ms=sum(layout["durations_ms"][:4]),
                                   direction_model_xyz=coords(vector/np.linalg.norm(vector)))]
        for event in layout.get("events",[]):
            position = tracks[event["frame"]][event["marker"]]
            if "position_model_xyz" in event and not np.allclose(event["position_model_xyz"],position):
                raise ValueError(f"{asset}/{mode}: posed marker differs from published event")
            event["position_model_xyz"] = position
            if event.get("baked_projectile_frames")==0:
                event.update(handoff_model_xyz=position,handoff_time_ms=event["time_ms"])
        yield mode,meta,frames
