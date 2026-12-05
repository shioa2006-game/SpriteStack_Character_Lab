"""Check actual contact geometry or the authored virtual socket in the release pose."""
import argparse
from importlib import import_module
from pathlib import Path
import numpy as np

from exporters.guildward.profile import DIRECTIONS,ROOT,project
from exporters.guildward.v1.actors import pose_clip
from exporters.guildward.v1.order import ASSETS,BATCHES,scale
from research.gw30.verify import Clip
from spritestack.character import load_character,read_json
from spritestack.rig import Biped


def pixel_distance(point, occupied):
    # Compare on the sampled voxel surface in each yaw. Another part can occlude
    # that point in the composite. Keep both the XYZ offset and the raster error.
    closest=occupied[np.linalg.norm(occupied-point,axis=1).argmin()]
    errors={}
    for d in DIRECTIONS:
        target=np.rint(project(point,d))
        pixels=np.rint(project(occupied,d))
        errors[d]=int(abs(pixels-target).max(axis=1).min())
    return dict(nearest_xyz=closest.round(5).tolist(),distance_model=round(float(np.linalg.norm(point-closest)),5),
                max_axis_px=max(errors.values()),by_direction_px=errors)


def measure(root):
    results={}
    for name,a in ASSETS.items():
        source=ROOT/(a.get("source") or "")
        if "attack" not in a["motions"] or not (source.parent/"character.json").is_file():continue
        actor=load_character(source.with_name("character.json"))
        rig=Biped(actor)
        clip=Clip(root/BATCHES[a["batch"]-1],name,"attack")
        event=clip.layout["events"][0]
        f=event["frame"];s=scale(a)
        for i,(joints,matrices,volume,parts,grid,key) in enumerate(pose_clip(actor,rig,"attack")):
            if i!=f:continue
            marker=event["marker"]
            target=np.asarray(event.get("handoff_model_xyz",event["position_model_xyz"]))
            if name=="archer":
                previous=clip.layout["points_xyz_by_frame"][f-1]
                assert np.allclose(target,previous["arrow_tip"]) and not (parts==max(actor.parts.values())+1).any()
                results[name]=dict(virtual_socket="previous nocked tip; no projectile in release pose",max_axis_px=0)
                break
            if marker=="arrow_tip":
                owner=max(actor.parts.values())+1
            elif marker=="club_contact":
                owner=actor.parts["club"]
            else:
                owner=actor.parts[next(n for n,r in rig.attachments.items() if r["marker"]==marker)]
            occupied=(grid.origin+(np.argwhere(parts==owner)[:,::-1]+.5)*grid.spacing)*s
            result=pixel_distance(target,occupied)
            results[name]=result
            break
    for name in ("bat","slime","wisp","wolf","turtle","boar","boarbare"):
        base="boar" if name=="boarbare" else name
        module=import_module(f"monsters.{base}.build_model")
        folder=ROOT/"monsters"/base
        motions=read_json(folder/"motions.json")
        for mode in (("attack","launch") if base=="boar" else ("attack",)):
            e=Clip(root/BATCHES[ASSETS[name]["batch"]-1],name,mode).layout["events"][0]
            key=motions.get("clips",motions)[mode]["keys"][e["frame"]]
            if isinstance(key,str):key=motions["poses"][key]
            point=np.array(e["position_model_xyz"])
            if base=="bat":
                m,p,j=module.build(key)
                mask=m==list(module.RIG["palette"]).index("tooth")+1
                grid=module.GRID
            else:
                if base=="turtle":
                    skin,j=module.pose(key)
                elif base=="boar":
                    skin,j=module.pose(key,name=="boar")
                else:
                    skin,j=module.build(read_json(folder/"model.json"),key)
                grid=skin.grid
                if base=="turtle":
                    soles=[]
                    for side in ("L","R"):
                        limb="fore_"+side
                        vox=grid.origin+(np.argwhere(skin.parts==skin.owners[limb])[:,::-1]+.5)*grid.spacing
                        target=np.asarray(j[limb+"_sole"])
                        soles.append(vox[np.linalg.norm(vox-target,axis=1).argmin()])
                    results[name]=pixel_distance(point,np.mean(soles,axis=0)[None,:])
                    continue
                part={"slime":"gel","wisp":"core","wolf":"jaw","boar":"tusk_R" if mode=="attack" else "snout"}[base]
                mask=skin.parts==skin.owners[part]
            occupied=grid.origin+(np.argwhere(mask)[:,::-1]+.5)*grid.spacing
            results[name+("/launch" if mode=="launch" else "")]=pixel_distance(point,occupied)
    return results


if __name__=="__main__":
    import json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    results=measure(args.root)
    if any(r["max_axis_px"]>1 for r in results.values()):
        raise ValueError({n:r for n,r in results.items() if r["max_axis_px"]>1})
    args.out.write_text(json.dumps(results,indent=2)+"\n",encoding="utf8")
    print({n:r["max_axis_px"] for n,r in results.items()})
