"""Lossless atlas repacking and model-space object poses at the accepted floor scale."""
from copy import deepcopy
from dataclasses import replace
from functools import lru_cache

import numpy as np
from PIL import Image

from objects.bake import load, pose, render_pose
from research.objects01a.verify_scale import Atlas
from spritestack.character import read_json
from ..profile import DIRECTIONS, GRID_Z, ROOT, camera
from ..sources import static
from .actors import bounds, source_meta
from .order import gain


def layout(meta, mode):
    return meta["animations"][mode] if mode in meta.get("animations",{}) else meta["neutral"]


def unpack(sheet, meta, mode):
    data = layout(meta,mode)
    moving = mode in meta.get("animations",{})
    w,h = data["cell"]
    result = []
    for f in range(data.get("columns",1)):
        row = []
        for d in range(8):
            x,y = (f*w,d*h) if moving else (d*w,0)
            tile = sheet.crop((x,y,x+w,y+h))
            box = tile.getbbox()
            row.append((tile.crop(box),(np.array(box[:2])-data["anchor"]).tolist()))
        result.append(row)
    return result


def lab_clip(asset, mode):
    base = ROOT/"guildward-lab/gw30"
    folder = base/asset
    meta = read_json(folder/("metadata.json" if mode=="idle" else mode+".json"))
    with Image.open(folder/(mode+".png")) as image:
        frames = unpack(image,meta,mode)
    if asset == "wolf":
        source = read_json(base/"evidence/wolf.json")[mode]["frames"]
        layout(meta,mode).update(points_xyz_by_frame=[f["points"] for f in source],
                                 sole_z_by_frame=[f["sole_z"] for f in source])
        meta["placement"] = dict(occupied_tiles=[[0,0]],origin="four paws")
    return mode,meta,frames


@lru_cache(maxsize=4)
def atlas(study):
    return Atlas(ROOT/"docs/studies"/study/"game")


def atlas_for(asset):
    for study in ("chapter1","chapter2","guildhall","objects01"):
        source = atlas(study)
        if any(k.startswith(asset+"/") for k in source.data):
            return source
    raise ValueError(f"{asset}: no game projection atlas")


def atlas_clip(asset, mode):
    source = atlas_for(asset)
    key = f"{asset}/{mode}"
    meta = source_meta(asset,mode)
    frames = [[source.cell(key,d,f) for d in DIRECTIONS] for f in range(len(source.data[key]["S"]))]
    if asset=="wind_chime" and mode=="ringing":
        layout(meta,mode).update(loop=False,next="rung")
    return mode,meta,frames


def ring_with_post(model, rule):
    from objects.iron_ring.build_model import build
    spec = deepcopy(model.spec)
    spec["source_grid"]["origin_xyz"][1] = -6
    body = build(spec)
    for key,mat in (("post_bounds","edge"),("base_bounds","iron")):
        low,high = rule[key]
        mask = (body.parts==0)
        for axis,a,b in zip((body.x,body.y,body.z),low,high):
            mask &= (axis>=a)&(axis<b)
        body.paint(mask,mat,"plate")
    return replace(model,model=body.materials,part_ids=body.parts,source_grid=body.grid,posed_grid=body.grid)


def gate_pose(model, height, lift):
    vol,parts = model.model.copy(),model.part_ids.copy()
    grille = parts==model.parts["grille"]
    vol[grille],parts[grille] = 0,0
    z,y,x = np.nonzero(grille)
    raised = z + round(lift/model.source_grid.spacing[2])
    keep = model.source_grid.origin[2]+(raised+.5)*model.source_grid.spacing[2]<27
    target = (raised[keep],y[keep],x[keep])
    vol[target] = model.model[z[keep],y[keep],x[keep]]
    parts[target] = model.parts["grille"]
    factor = np.array([1,1,height])
    grid = replace(model.source_grid,origin=model.source_grid.origin*factor,spacing=model.source_grid.spacing*factor)
    return vol,parts,grid,None,0.


def model_clip(model, mode, z_gain, rule):
    asset = model.spec["id"]
    state = deepcopy(model.spec["views"][rule.get("source_state",mode)])
    state.update({k:v for k,v in rule.items() if k in ("angles_deg","durations_ms","loop","next")})
    if "post_bounds" in rule:
        model = ring_with_post(model,rule)
    place = state["placement"]
    height = rule.get("height_ratio",1)
    if "lift" in rule:
        place["points_xyz"] = {k:[x,y,z*height] for k,(x,y,z) in place["points_xyz"].items()
                               if not (height!=1 and k.startswith("r"))}
        place["walk_blocking"] = not mode.startswith("open")
    place.setdefault("points_xyz",{}).update(rule.get("points_xyz",{}))
    geometry = deepcopy(model.spec["geometry"])
    if "lift" in rule:
        geometry["rest_dimensions_xyz"][2] *= height
        for k in ("travel_model","retract_at_z"):
            geometry["slide"][k] *= height
        geometry["lamp_flags"] = [] if height != 1 else geometry["lamp_flags"]
        geometry["lamp_layouts"] = [] if height != 1 else [4,6]
    if "mount" in rule:
        geometry["mount_plane"] = rule["mount"]
        geometry["origin"] = "base on ground; plate on post"
    if asset in ("boulder","treasure_chest"):
        geometry["body_half_width"] = 8
        geometry["body_height"] = (22 if asset=="boulder" else 15)/z_gain
    meta = dict(object=asset,state=mode,geometry=geometry,placement=place)
    for key in ("rotation",):
        if key in model.spec:
            meta[key] = model.spec[key]
    if "include" in state:
        meta["module"] = dict(parts=state["include"],offset_xyz=state.get("offset_xyz",[0,0,0]))
    moving = "durations_ms" in state
    values = rule.get("lift",state["angles_deg"])
    data = {}
    if moving:
        data.update(rows=list(DIRECTIONS),columns=len(values),durations_ms=state["durations_ms"],loop=state["loop"])
        if "next" in state:
            data["next"] = state["next"]
        meta["animations"]={mode:data}
    else:
        data.update(static()["neutral"])
        meta["neutral"]=data
    if "lift" in rule:
        data["lift_z_by_frame"] = [v*height for v in values]
        data["lamp_layouts"] = geometry["lamp_layouts"]
    else:
        data["angles_deg"] = values
    anchor = model.spec["anchor"]
    view = dict(model.config["view"],camera=camera(anchor))
    target = replace(model,config={"view":view})
    frames,boxes,lifts = [],[],[]
    for v in values:
        vol,parts,grid,_,shift = gate_pose(model,height,v) if "lift" in rule else pose(model,state,v)
        boxes.append(bounds(parts,grid,1))
        factor = np.array([1,1,1 if asset in ("boulder","treasure_chest") else GRID_Z*z_gain])
        grid = replace(grid,origin=grid.origin*factor,spacing=grid.spacing*factor)
        row=[]
        for tile in render_pose(target,vol,parts,grid):
            box = tile.getbbox()
            row.append((tile.crop(box),(np.array(box[:2])-anchor).tolist()))
        frames.append(row)
        lifts.append(shift)
    data["bounds_xyz_by_frame"] = boxes
    if "post_bounds" in rule:
        geometry["rest_dimensions_xyz"] = (np.array(boxes[0][1])-boxes[0][0]).tolist()
    if model.spec.get("rotation",{}).get("settle"):
        data["floor_adjustment_z"] = lifts
    return mode,meta,frames


def object_clips(asset):
    name = asset["asset_id"]
    folder = ROOT/"objects"/name
    rules = read_json(folder/"gw30.json") if (folder/"gw30.json").exists() else {}
    model = None
    for work,modes in asset["work"].items():
        for mode in modes:
            if work=="A":
                yield (lab_clip if name in ("wooden_crate","stone_pillar") else atlas_clip)(name,mode)
            elif name=="display_shelf":
                _,meta,frames=atlas_clip(name,mode)
                points = meta["placement"]["points_xyz"]
                for obsolete in ("slots3_10","slots3_11"):
                    points.pop(obsolete,None)
                points.update(rules[mode]["points_xyz"])
                meta["placement"]["display_layouts"]=rules[mode]["layouts"]
                meta["geometry"]["trophy_layout"]="Use the smallest display_layouts capacity that fits; acquisition order."
                yield mode,meta,frames
            else:
                if model is None:
                    model=load(folder)
                yield model_clip(model,mode,gain(asset),rules.get(mode,{}))
