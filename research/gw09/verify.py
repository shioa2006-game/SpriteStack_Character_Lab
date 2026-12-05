"""Audit the order, source geometry, original atlas offsets, clocks and independent rebake."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image

from exporters.guildward.profile import DIRECTIONS, PROJECTION, ROOT, project
from exporters.guildward.v1.__main__ import ORDER_COMMIT
from exporters.guildward.v1.order import ORDER, ASSETS, BATCHES, clips, gain, scale
from research.gw30.spatial import world_xy
from research.gw30.verify import Clip, aligned
from research.objects01a.verify_scale import Atlas
from research.verify_objects import check
from spritestack.character import load_character, read_json

NAMES = list(DIRECTIONS)
COUNTS = [(5,20),(10,40),(19,48),(16,37),(3,30),(10,15),(9,13)]
HEAD = dict(rico=25,gard=33.5,sena=36,tobi=31.5,nagi=28.5,kid=20.5,mitsu=20.5,fisher=29.5,hans=29.5,dora=32,rou=32)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(root):
    return {p.relative_to(root).as_posix():sha(p) for p in sorted(root.rglob("*"))
            if p.is_file() and p!=root/"SHA256SUMS"}


def checksums(root):
    lines=(root/"SHA256SUMS").read_text(encoding="utf8").splitlines()
    actual=inventory(root)
    check(lines==[f"{value}  {key}" for key,value in actual.items()],str(root)+" checksums")


def canonical_game(game):
    raw=subprocess.check_output(["git","-C",str(game),"show",ORDER_COMMIT+":design/SPRITESTACK_FULL_EXPORT_ORDER.json"])
    check(json.loads(raw)==ORDER,"pinned game order differs")
    for name in ("boulder-original","chest-original"):
        for path in (game/"assets/spritestack"/name).iterdir():
            rel=path.relative_to(game).as_posix()
            raw=subprocess.check_output(["git","-C",str(game),"show",ORDER_COMMIT+":"+rel])
            if path.suffix==".js":
                check(raw.decode().splitlines()==path.read_text(encoding="utf8").splitlines(),rel)
            else:
                check(raw==path.read_bytes(),rel)


def drift(points, g):
    if not points:
        return 0
    points=np.asarray(points,dtype=float)
    check(points.ndim==2 and points.shape[1]==3 and np.isfinite(points).all(),"finite local XYZ")
    worst=0
    for h in (0,2,4,6):
        for k in range(8):
            d=NAMES[(1+k-h)%8]
            root=(2.5,3.25,2)
            sprite=np.rint(world_xy([0,0,0],k,h,root)) + project(points,d,g)
            # Independently apply world yaw, tiles, terrain height and the camera basis.
            angle,theta=np.deg2rad([-45*h,-45*(1+k)])
            x,y,z=points.T
            a=root[0]+(x*np.cos(angle)-y*np.sin(angle))/14
            b=root[1]+(x*np.sin(angle)+y*np.cos(angle))/14
            world=np.stack((16*np.sqrt(2)*(a*np.cos(theta)+b*np.sin(theta)),
                8*np.sqrt(2)*(-a*np.sin(theta)+b*np.cos(theta))-8*root[2]-g*z),axis=1)
            worst=max(worst,int(abs(np.rint(world)-np.rint(sprite)).max()))
    return worst


def asset_checks(root, row, entry, game, other):
    name=row["asset_id"]
    s,g=scale(row),gain(row)
    modes=clips(row)
    check(list(entry["sheets"])==modes and len(modes)==len(set(modes)),name+" clip order")
    check(entry["game_ids"]==row["game_ids"] and entry["bake_scale"]==s and entry["source_z_to_model"]==g,name+" scale")
    check(entry["work"]==row["work"] and (ROOT/entry["source"]).is_file(),name+" source")
    totals=Counter()
    log=dict(events=[],max_projection_error_px=0,min_margin_px=999)
    sheets={}
    files=set()
    if "A" in row["work"] and row.get("atlas","").startswith("docs"):
        atlas=Atlas((ROOT/row["atlas"]).with_suffix(""))
    for mode in modes:
        paths=entry["sheets"][mode]
        check(paths==[f"{name}/{mode}.png",f"{name}/"+("metadata.json" if mode=="idle" else mode+".json")],name+" paths")
        files.update(paths)
        c=sheets[mode]=Clip(root,name,mode)
        m,d=c.meta,c.layout
        check((m["asset_id"],m["clip"],m["spec"],m["bake_scale"],m["source_z_to_model"])==
              (name,mode,ORDER["spec"],s,g),f"{name}/{mode} format")
        check(c.moving==(mode in row["motions"]) and d["rows" if c.moving else "directions"]==NAMES,mode+" directions")
        check(m["camera_yaw_deg"]==DIRECTIONS and m["camera"]["pitch_deg"]==30 and
              np.isclose(m["camera"]["pixels_per_unit"],32/(14*np.sqrt(2))) and m["camera"]["base_pivot"]==c.anchor,mode+" camera")
        w,h=c.cell
        check(all(type(a)==int and 0<=a<l for a,l in zip(c.anchor,c.cell)) and
              c.image.size==((w*c.count,h*8) if c.moving else (w*8,h)),mode+" size")
        check(hashlib.sha256(c.image.tobytes()).hexdigest()==d["rgba_sha256"],mode+" pixel digest")
        prior=None
        if mode in row["work"].get("A",[]) and row["atlas"].startswith("guildward"):
            prior=Clip(ROOT/"guildward-lab/gw30",name,mode)
        for direction in NAMES:
            for f in range(c.count):
                frame=c.frame(direction,f)
                box=frame.getbbox()
                check(box is not None,f"{name}/{mode}/{direction}/{f} empty")
                margin=min(box[0],box[1],w-box[2],h-box[3])
                check(margin>=1,f"{name}/{mode}/{direction}/{f} crop")
                log["min_margin_px"]=min(log["min_margin_px"],margin)
                if prior or mode in row["work"].get("A",[]):
                    ref=prior.trimmed(direction,f) if prior else atlas.cell(name+"/"+mode,direction,f)
                    aligned(c.trimmed(direction,f),ref,f"{name}/{mode}/{direction}/{f}")
                    totals["reuse_cells"]+=1
        if other:
            with Image.open(other/paths[0]) as second:
                check(second.mode=="RGBA" and np.array_equal(c.image,second),f"{name}/{mode} rebuilt pixels")
            check(read_json(other/paths[1])==m,f"{name}/{mode} rebuilt JSON")
        place=m.get("placement",{})
        points=list(place.get("points_xyz",{}).values())
        support=place.get("support_centers_xyz",[])
        if "support_center_xyz" in place:
            support=[place["support_center_xyz"]]+support
        points.extend(support)
        if support and "game_support_steps" in place:
            check(all(np.isclose(p[2]*g,8*place["game_support_steps"]) for p in support),f"{name}/{mode} support")
        if "rotation" in m:
            points.append(m["rotation"]["pivot_xyz"])
        if c.moving:
            times=d["durations_ms"] if "durations_ms" in d else [1000/d["fps"]]*c.count
            check(len(times)==c.count and min(times)>0 and np.isfinite(times).all(),mode+" clock")
            check(isinstance(d["loop"],bool) and (d["loop"] or d.get("hold_last") or d.get("next") in modes),mode+" terminal")
            if "next" in d:
                check(d["next"] in modes,mode+" target")
            src=ROOT/"docs/assets"/name/(mode+".json")
            original=read_json(src).get("animations",{}).get(mode,{}) if src.exists() else {}
            for field in ("durations_ms","fps","phase_names","poses","contact"):
                if field in original:
                    check(original[field]==d[field],f"{name}/{mode} original {field}")
            if "suggested_forward_per_frame_model_units" in original:
                stride=d["suggested_forward_per_frame_model_units"]
                check(np.isclose(stride,original["suggested_forward_per_frame_model_units"]*s),name+" stride")
                if mode=="walk":
                    log["stride"]=stride
            contact=d.get("contact") or d.get("gallop_contact",{})
            if "inclusive_stance_cyclic" in contact:
                maximum=0
                for side,stance in contact["inclusive_stance_cyclic"].items():
                    for foot in contact.get("diagonal_pairs",{}).get(side,[contact["sole_markers"][side]]):
                        for f in stance:
                            if "sole_z_by_frame" in d:
                                soles=d["sole_z_by_frame"][f]
                                check(abs(soles[foot] if foot in soles else soles[side])<=.5*s,name+" stance sole")
                            else:
                                check(foot.removesuffix("_sole") in d["ground_parts_by_frame"][f],name+" contact voxel")
                        for a,b in zip(stance,stance[1:]):
                            xyz=[d["points_xyz_by_frame"][f][foot] for f in (a,b)]
                            maximum=max(maximum,float(abs(np.subtract(xyz[1],xyz[0])+[0,stride,0]).max()))
                check(maximum<1e-5,name+" moving floor")
                log["stance_drift_model"]=round(maximum,7)
            for event in d.get("events",[]):
                f=event["frame"]
                pos=event["position_model_xyz"]
                check(0<=f<c.count and np.isclose(sum(times[:f]),event["time_ms"]) and
                      np.isclose(np.linalg.norm(event["direction_model_xyz"]),1),name+" event clock/direction")
                tracks=d["points_xyz_by_frame"]
                check(np.allclose(pos,tracks[f][event["marker"]]),name+" pose event")
                points.append(pos)
                for src_event in original.get("events",[]):
                    if src_event["name"]==event["name"]:
                        check(np.allclose(pos,np.asarray(src_event["position_model_xyz"])*s) and
                              np.allclose(event["direction_model_xyz"],src_event["direction_model_xyz"]),name+" source event")
                if "baked_projectile_frames" in event:
                    count=event["baked_projectile_frames"]
                    check(event["handoff_time_ms"]==sum(times[:f+count]),name+" projectile clock")
                    expected=np.asarray(pos)+event.get("preview_distance",0)*np.array(event["direction_model_xyz"])
                    check(np.allclose(expected,event["handoff_model_xyz"]),name+" projectile socket")
                    points.append(event["handoff_model_xyz"])
                log["events"].append([event["name"],f,event["time_ms"],event.get("handoff_time_ms")])
        for frame in d.get("points_xyz_by_frame",[]):
            points.extend(frame.values())
        error=drift(points,g)
        log["max_projection_error_px"]=max(log["max_projection_error_px"],error)
        check(error<=1,f"{name}/{mode} world vs camera")
        if game and name in ("boulder","treasure_chest"):
            folder=game/"assets/spritestack"/("boulder-original" if name=="boulder" else "chest-original")
            ref=json.loads((folder/"catalog.js").read_text(encoding="utf8").split(" = ",1)[1].strip().removesuffix(";"))[mode]
            with Image.open(folder/(mode+".png")) as original:
                check(np.array_equal(original,c.image) and c.anchor==ref["anchor"] and c.cell==ref["cell"],name+" original")
            totals["original_cells"]+=8*c.count
        totals.update(png=(root/paths[0]).stat().st_size,json=(root/paths[1]).stat().st_size,
                      rgba=w*h*c.count*8*4,cells=c.count*8,sheets=1,motions=int(c.moving))
    expected={(n,int(f),int(t)) for n,f,t in re.findall(r"(\w+) f(\d+) (\d+)ms",row["event"],re.ASCII)}
    check(expected=={tuple(e[:3]) for e in log["events"]},name+" ordered events")
    check({p.relative_to(root).as_posix() for p in (root/name).iterdir()}==files,name+" unexpected file")
    if "idle" in sheets and "head_top_z" in sheets["idle"].meta.get("geometry",{}):
        geometry=sheets["idle"].meta["geometry"]
        actor=load_character((ROOT/entry["source"]).with_name("character.json"))
        indices=np.where(actor.part_ids==actor.parts["head"])[0]
        head=(actor.source_grid.origin[2]+(indices.max()+1)*actor.source_grid.spacing[2])*s
        check(np.isclose(head,geometry["head_top_z"]),name+" head")
        if name in HEAD:
            check(np.isclose(head,HEAD[name]*s),name+" specified height")
        log.update(head_z=head,body_half_width=geometry["body_half_width"],body_height=geometry["body_height"],
                   shadow_radii_xy=geometry["shadow_radii_xy"],hp_xyz=geometry["hp_xyz"],hit_fx_xyz=geometry["hit_fx_xyz"])
    for mode,start,end in [("topple","idle","fallen"),("opening","idle","open"),("lowering","idle","lowered"),
                           ("lifting","idle","open"),("lifting3","idle3","open3"),("roll","idle",None)]:
        if mode in sheets:
            for direction in NAMES:
                aligned(sheets[mode].trimmed(direction),sheets[start].trimmed(direction),mode+" start")
                if end:
                    aligned(sheets[mode].trimmed(direction,-1),sheets[end].trimmed(direction),mode+" end")
    if name=="boulder":
        a=sheets["roll"]
        check(a.meta["rotation"]["rolling_radius_model"]==8.5 and a.layout["angles_deg"]==list(range(0,360,30))
              and all(b[0][2]==0 for b in a.layout["bounds_xyz_by_frame"]),"rolling floor")
    if name=="treasure_chest":
        a=sheets["opening"]
        check(a.meta["rotation"]["pivot_xyz"]==[0,-5,6] and a.layout["angles_deg"][-1]==104
              and sum(a.layout["durations_ms"])==500,"lid hinge")
    if name=="display_shelf":
        p=sheets["empty"].meta["placement"]["points_xyz"]
        from objects.bake import load
        from research.verify_objects import sample
        model=load(ROOT/"objects"/name)
        for n,count in [(2,6),(3,9),(4,17)]:
            sockets=np.array([p[f"slots{n}_{i+1}"] for i in range(count)])
            check(len(np.unique(sockets,axis=0))==count and np.all(sample(model.source_grid,model.part_ids,
                  sockets-[0,0,.25])==model.parts["cabinet"]),"display socket on wood")
    if name in ("turtle","boar","boarbare"):
        box=sheets["idle"].layout["bounds_xyz_by_frame"][0]
        size=np.subtract(box[1],box[0]).tolist()
        log["rest_dimensions"]=size
        check(size=={"turtle":[31,44,21.5],"boar":[19,38,26],"boarbare":[18,38,24]}[name],name+" boss size")
        check(all(box[0][2]==0 for c in sheets.values() for box in c.layout["bounds_xyz_by_frame"]),name+" floor")
        if name=="turtle":
            q=read_json(ROOT/"monsters/turtle/quality.json")
            pairs=[(m,f,state,0) for m,ends in q["endpoints"].items()
                   for f,state in zip((0,-1),ends) if state]
            check("carapace" in sheets["overturned"].layout["ground_parts_by_frame"][0],"overturned shell")
        else:
            pairs=read_json(ROOT/"monsters/boar/quality.json")["matching_endpoints"]
            check(set(sheets["idle"].layout["ground_parts_by_frame"][0])=={"fore_R","fore_L","hind_R","hind_L"},"four hooves")
        for m,f,n,i in pairs:
            for direction in NAMES:
                aligned(sheets[m].trimmed(direction,f),sheets[n].trimmed(direction,i),name+" "+m+" to "+n)
    log.update(totals)
    return log


def verify(root,batches,game=None,other=None,hashes=False):
    if game:
        canonical_game(game)
    report={}
    for number in batches:
        folder=BATCHES[number-1]
        base=root/folder
        manifest=read_json(base/"manifest.json")
        rows=[a for a in ASSETS.values() if a["batch"]==number]
        check(manifest["spec"]==ORDER["spec"] and manifest["projection"]==PROJECTION and
              manifest["order_commit"]==ORDER_COMMIT and manifest["runtime_scale"]==1 and
              all(re.fullmatch("[0-9a-f]{40}",manifest[k]) for k in ("source_commit","exporter_commit")),"manifest identity")
        check(list(manifest["assets"])==[r["asset_id"] for r in rows] and
              {p.name for p in base.iterdir() if p.is_dir()}==set(manifest["assets"]),folder+" inventory")
        if other:
            check(manifest==read_json(other/folder/"manifest.json"),folder+" rebuilt manifest")
        if hashes:
            checksums(base)
        results={}
        for a in rows:
            name=a["asset_id"]
            results[name]=asset_checks(base,a,manifest["assets"][name],game,other/folder if other else None)
        if number==5:
            for mode in clips(ASSETS["boar"]):
                a,b=[Clip(base,n,mode) for n in ("boar","boarbare")]
                for key in ("anchor","cell","phase_names","events","durations_ms","fps","loop","next","points_xyz_by_frame","contact"):
                    check(a.layout.get(key)==b.layout.get(key),"boar coat sync "+mode+"/"+key)
        check((len(results),sum(r["sheets"] for r in results.values()))==COUNTS[number-1],folder+" count")
        report[folder]=results
        print("PASS",folder,len(results),sum(r["sheets"] for r in results.values()),flush=True)
    if hashes and set(batches)==set(range(1,8)):
        checksums(root)
        index=read_json(root/"index.json")
        check(index["spec"]==ORDER["spec"] and [b["manifest"] for b in index["batches"]]==
              [n+"/manifest.json" for n in BATCHES],"integrated index")
        for receipt in index["batches"]:
            check(receipt["sha256"]==sha(root/receipt["manifest"]),"indexed manifest digest")
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--batch",type=int,nargs="+",choices=range(1,8),default=list(range(1,8)))
    p.add_argument("--compare",type=Path)
    p.add_argument("--game",type=Path)
    p.add_argument("--hashes",action="store_true")
    p.add_argument("--report",type=Path)
    args=p.parse_args()
    result=verify(args.root,args.batch,args.game,args.compare,args.hashes)
    if args.report:
        args.report.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
