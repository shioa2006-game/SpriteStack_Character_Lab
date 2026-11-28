"""Independently rebuild both projections, then check poses and the placement contract."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from objects.bake import DIRECTIONS, ROOT, load, pose
from research.chapter1.export import export
from research.verify_objects import centers, check_art, check_support, compare_files, read_frames, same
from spritestack.character import read_json
from .export import IDS


def mechanisms(model):
    for key,view in model.spec["views"].items():
        placement=view["placement"]
        assert placement["occupied_tiles"]==[[0,0]] and placement["points_xyz"]["origin"]==[0,0,0]
        joint=model.spec.get("rotation")
        if not joint:
            continue
        pivot=np.array(joint["pivot_xyz"])
        offset=np.array(view.get("offset_xyz",[0,0,0]))
        for angle in view["angles_deg"]:
            vol,parts,grid,matrices,_=pose(model,view,angle)
            for name in joint["parts"]:
                if matrices[name] is not None:
                    r,t=matrices[name]
                    assert np.allclose(r@pivot+t,pivot+offset), (key,angle,name)
            floor=centers(grid,vol!=0)[:,2].min()-grid.spacing[2]/2
            assert abs(floor)<=.5, (key,angle,floor)
            if model.spec["id"]=="hook_lever":
                r,t=matrices["arm"]
                assert np.allclose(r@np.array([0,0,18])+t,placement["points_xyz"]["handle"],atol=.0001)
            if model.spec["id"]=="village_windmill":
                tube=centers(grid,parts==model.parts["sails"])
                assert np.hypot(tube[:,0],tube[:,2]-pivot[2]).min()<1, "rotor missed shaft"


def verify(out):
    export(out,IDS)
    docs=ROOT.parent/"docs"
    study=docs/"studies/chapter2"
    atlas=read_json(study/"game.json")
    same(Image.open(study/"game.png"),Image.open(out/"study/game.png"),"game atlas RGBA")
    for name in ("game.json","placement.json"):
        assert read_json(study/name)==read_json(out/"study"/name),name
    sockets=read_json(study/"placement.json")
    tile_atlas=Image.open(study/"game.png").convert("RGBA")
    cells=0
    for id in IDS:
        folder=ROOT/id
        model=load(folder)
        quality=read_json(folder/"quality.json")
        with np.load(out/"models"/(id+".npz")) as fresh:
            same(fresh["slices"],model.model,id+" materials")
            same(fresh["parts"],model.part_ids,id+" parts")
        dest=docs/"assets"/id
        compare_files(out/"assets"/id,dest)
        frames,count,margin=read_frames(dest,model,quality)
        check_art(model,quality,frames)
        check_support(model,quality)
        p=centers(model.source_grid,model.model!=0)
        same(np.ptp(p,axis=0)+model.source_grid.spacing,model.spec["geometry"]["rest_dimensions_xyz"],id+" source bounds")
        base=p[:,2].min()-model.source_grid.spacing[2]/2
        assert base==(12 if id=="hanging_icicle" else 0), (id,base)
        mechanisms(model)
        for state,view in model.spec["views"].items():
            key=id+"/"+state
            assert list(atlas[key])==list(DIRECTIONS)
            for direction,entries in atlas[key].items():
                assert len(entries)==len(view["angles_deg"])
                for metric in ("game","lab"):
                    assert sockets[key]["offsets_px_from_anchor"][metric][direction]["origin"]==[0,0]
                for entry in entries:
                    x,y,w,h=entry["rect"]
                    assert 0<=x<x+w<=tile_atlas.width and 0<=y<y+h<=tile_atlas.height
                    assert tile_atlas.crop((x,y,x+w,y+h)).getbbox()==(0,0,w,h)
        cells+=count
        print(f"{id}: {count} cells; margin {margin}px")
    scene=read_json(study/"scenes.json")["snow"]
    for field in ("road","snow"):
        section=read_json(study/"scenes.json")[field]
        assert all(len(row)==11 for row in section["heights"]+section["tiles"])
        assert len(section["heights"])==len(section["tiles"])==8
    bridge=next(i for i in scene["items"] if i["id"]=="drawbridge")
    lever=next(i for i in scene["items"] if i["id"]=="hook_lever")
    assert bridge["heading"]==6 and bridge["grade"]==32 and bridge["xy"]==[7.5,3]
    assert lever["xy"]==[8,2] and scene["heights"][3][6:9]=="4.4"
    ice=load(ROOT/"hanging_icicle")
    tip=ice.spec["views"]["falling"]["placement"]["points_xyz"]["tip"]
    vol,_,grid,_,_=pose(ice,ice.spec["views"]["falling"],0)
    assert centers(grid,vol!=0)[:,2].min()-grid.spacing[2]/2==tip[2]
    print(f"PASS 80 base cells; {cells} including states and phases. Both projections and placement match.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    verify(parser.parse_args().out)
