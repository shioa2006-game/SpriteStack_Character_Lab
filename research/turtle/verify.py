"""Verify the two support states, their clips, attack event, diagonal gait and source solid."""
import argparse
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

from monsters.biped import ROOT,read
from monsters.turtle.build_model import HERE,RIG,SPEC,pose
from objects.bake import DIRECTIONS
from research.verify_character import components
from spritestack.bake import require_margin

Q=read(HERE/"quality.json")
LEGS=Q["legs"]
DIRS=list(DIRECTIONS)


def verify_pose(name,s,j):
    assert s["bounds"][0][2]==0 and max(s["contact"].values())>0
    assert len([p for p in s["floor"] if p.startswith(("fore_","hind_"))])==4
    assert abs(j["tail_tip"][1]-j["neck_root"][1])>18
    # The shell cannot reverse the fore/aft axis on the flip.
    assert j["beak"][1]>j["neck_root"][1]>j["tail_tip"][1]
    if name=="overturned":
        assert s["contact"]["head"]>0 and s["contact"]["carapace"]>0
        assert all(s["floor"][part]>=Q["exposed_foot_clearance"] for part in LEGS)
        for d,seen in s["seen"].items():
            assert seen["plastron"]>=Q["exposed_plastron_pixels"], (name,d,seen["plastron"])
            assert seen["sand"]+seen["honey"]>=Q["exposed_sand_pixels"]
            if d in ("NW","NE"):
                assert sum(seen[part]>=Q["visible_leg_pixels"] for part in LEGS)>=Q["rear_diagonal_visible_legs"]
    if name=="idle":
        assert all(s["contact"][part]>0 for part in LEGS)
        for d,seen in s["seen"].items():
            assert seen["carapace"]>=Q["upright_shell_pixels"] and seen["plastron"]==0
            if d in ("S","SW","SE"):
                assert seen["eye"]>=Q["upright_front_eye_pixels"] and seen["fracture"]>0


def verify(work,dest):
    camera=read(work/"idle/metadata.json")["camera"]
    assert camera==dict(pitch_deg=24,pixels_per_unit=1.5,base_pivot=[32,57])
    still={}
    clips=read(HERE/"motions.json")
    stats=read(work/"all/measurements.json")
    joints=read(work/"all/joints.json")
    baked=read(work/"all/metadata.json")["animations"]
    cell=SPEC["cell"]
    pad=(cell-64)//2
    anchor=[32+pad,57+pad]
    margin=cell
    cells=0
    for mode in [*SPEC["states"],*clips]:
        single=mode in SPEC["states"]
        file="metadata" if mode=="idle" else mode
        meta=read(dest/(file+".json"))
        l=meta["neutral"] if single else meta["animations"][mode]
        assert l["cell"]==[cell,cell] and l["anchor"]==anchor
        assert (l["directions"] if single else l["rows"])==DIRS
        cols=1 if single else len(clips[mode]["keys"])
        if single:
            verify_pose(mode,read(work/mode/"measurements.json"),read(work/mode/"joints.json"))
            assert meta["camera"]==camera
        else:
            assert l==baked[mode] and l["columns"]==cols and l["loop"]==clips[mode]["loop"]
            for f,s in enumerate(stats[mode]):
                verify_pose("overturned" if mode=="struggle" else mode,s,joints[mode][f])
        with Image.open(dest/(mode+".png")) as sheet:
            assert sheet.mode=="RGBA" and sheet.size==(cell*(8 if single else cols),cell*(1 if single else 8))
            assert hashlib.sha256(sheet.tobytes()).hexdigest()==l["rgba_sha256"]
            if single:
                still[mode]=[]
            for row,d in enumerate(DIRS):
                masks=[]
                for f in range(cols):
                    x,y=(row,0) if single else (f,row)
                    tile=sheet.crop((x*cell,y*cell,(x+1)*cell,(y+1)*cell))
                    require_margin(tile,f"{mode}/{d}/{f}")
                    a,b,c,h=tile.getbbox()
                    margin=min(margin,a,b,cell-c,cell-h)
                    if single:
                        still[mode].append(tile.tobytes())
                    elif mode in Q["endpoints"]:
                        for idx,state in zip((0,cols-1),Q["endpoints"][mode]):
                            if state and idx==f:
                                assert tile.tobytes()==still[state][row], (mode,d,f,state)
                    masks.append(np.asarray(tile)[:,:,3]>0)
                if not single and l["loop"]:
                    diff=np.count_nonzero(masks!=np.roll(masks,1,axis=0),axis=(1,2))
                    assert diff[0]<=max(diff[1:])*1.5+4, (mode,d,"loop",diff)
        with Image.open(dest/(mode+".gif")) as gif:
            assert gif.n_frames==(8 if single else cols)
            duration=0
            for i in range(gif.n_frames):
                gif.seek(i)
                duration+=gif.info["duration"]
            times=2800 if single else (sum(l["durations_ms"]) if "durations_ms" in l else 1000*cols/l["fps"])
            assert abs(duration-times)<=6
        cells+=8*cols
    assert margin>=Q["minimum_margin_px"]
    walk=baked["walk"]
    max_drift=0
    for side,pair in walk["contact"]["diagonal_pairs"].items():
        support=walk["contact"]["inclusive_stance_cyclic"][side]
        for foot in pair:
            for f,s in enumerate(stats["walk"]):
                assert (s["contact"][foot.removesuffix("_sole")]>0)==(f in support)
            for f,g in zip(support,support[1:]):
                delta=np.subtract(joints["walk"][g][foot],joints["walk"][f][foot])
                delta[1]+=walk["suggested_forward_per_frame_model_units"]
                max_drift=max(max_drift,np.max(abs(delta)))
    assert max_drift<1e-8
    slam=baked["attack"]
    event,=slam["events"]
    hit=event["frame"]
    assert slam["phase_names"][hit]=="slam" and event["time_ms"]==sum(slam["durations_ms"][:hit])
    assert event["position_model_xyz"]==joints["attack"][hit]["impact"]
    assert event["position_model_xyz"][1]>=Q["impact_minimum_forward"] and abs(event["position_model_xyz"][2])<=.25
    assert event["direction_by_row"]=={d:[0,0,-1] for d in DIRS}
    peak=slam["phase_names"].index("hold")
    for side in ("R","L"):
        assert all(s["contact"]["hind_"+side]>0 for s in stats["attack"])
        assert stats["attack"][peak]["floor"]["fore_"+side]>=Q["attack_front_clearance"]
        assert stats["attack"][hit]["contact"]["fore_"+side]>0
    # The same marked front chip rotates about Y. During the three edge keys the
    # local +X lip is the horizontal fulcrum, then the crown takes the load.
    for mode in ("flip","right","struggle"):
        for key,j in zip(clips[mode]["keys"],joints[mode]):
            a=np.radians(key.get("roll",key.get("rock",0)))
            x,y,z=RIG["front_notch"]
            offset=np.subtract(j["notch"],j["shell_origin"])
            assert np.allclose(offset,[x*np.cos(a)+z*np.sin(a),y,-x*np.sin(a)+z*np.cos(a)])
    for phase in ("catch_rim","pivot","over_center"):
        f=clips["flip"]["phase_names"].index(phase)
        key=clips["flip"]["keys"][f]
        px=RIG["shell_radii"][0]*np.cos(np.radians(key["roll"]))+key["shift"]
        assert abs(px)<Q["max_rim_pivot_drift"] and stats["flip"][f]["contact"]["carapace"]>0
    first_foot=clips["right"]["phase_names"].index("reach_floor")
    assert 0<sum(stats["right"][first_foot]["contact"][p]>0 for p in LEGS)<4
    assert all(stats["right"][-1]["contact"][p]>0 for p in LEGS)
    skin,_=pose({})
    archive=HERE/"model.npz" if dest.resolve()==(ROOT/"docs/assets/turtle").resolve() else work/"idle/model.npz"
    with np.load(archive) as stored:
        assert np.array_equal(stored["slices"],skin.materials) and np.array_equal(stored["parts"],skin.parts)
        assert np.array_equal(stored["origin"],skin.grid.origin)
    print(f"PASS {cells} cells, margin {margin}px, four-sole stance drift {max_drift:.3g}.")
    print(f"Slam F{hit+1}, {event['time_ms']}ms, {event['position_model_xyz']}.",flush=True)


def source_checks(dest):
    from research.turtle.build import render
    for name,key in SPEC["states"].items():
        tiles,_,_=render(key)
        with Image.open(dest/(name+".png")) as sheet:
            for i,tile in enumerate(tiles):
                w,h=tile.size
                assert tile.tobytes()==sheet.crop((i*w,0,(i+1)*w,h)).tobytes()
    clips=read(HERE/"motions.json")
    masks=[]
    for key in clips["breathe"]["keys"]:
        skin,_=pose(key)
        rigid=np.isin(skin.parts,[skin.owners["carapace"],skin.owners["plastron"]])
        masks.append(np.where(rigid,skin.materials,0))
    assert all(np.array_equal(m,masks[0]) for m in masks)
    walk=clips["walk"]
    centers=[]
    for key in walk["keys"]:
        skin,_=pose(key)
        floor=round(-skin.grid.origin[2]/skin.grid.spacing[2])
        pads={}
        for leg in LEGS:
            pp=np.argwhere(skin.parts[floor]==skin.owners[leg])[:,::-1]
            if len(pp):
                pads[leg+"_sole"]=skin.grid.origin[:2]+(pp.mean(axis=0)+.5)*skin.grid.spacing[:2]
        centers.append(pads)
    max_shift=0
    for side,pair in walk["contact"]["diagonal_pairs"].items():
        support=walk["contact"]["inclusive_stance_cyclic"][side]
        for f,g in zip(support,support[1:]):
            for foot in pair:
                delta=centers[g][foot]-centers[f][foot]+[0,walk["suggested_forward_per_frame_model_units"]]
                max_shift=max(max_shift,np.max(abs(delta)))
    assert max_shift<=.5
    print(f"PASS both regenerated static sheets, rigid breathing shell, painted sole drift {max_shift:.3g} units.")


def midpoints():
    clips=read(HERE/"motions.json")
    count=0
    for mode in ("attack","flip","right"):
        keys=clips[mode]["keys"]
        for a,b in zip(keys,keys[1:]):
            key={k:(a.get(k,0)+b.get(k,0))/2 for k in set(a)|set(b)}
            skin,j=pose(key)
            occupied=skin.parts!=0
            assert len(components(occupied))==1
            low=np.where(occupied)[0].min()
            assert skin.grid.origin[2]+low*.5==0 and j["beak"][1]>j["tail_tip"][1]
            assert all((skin.parts==skin.owners[p]).any() for p in LEGS)
            count+=1
    print("PASS",count,"intermediate poses, connected anatomy and floor contact.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("--midpoints",action="store_true")
    a=parser.parse_args()
    verify(a.work,ROOT/"docs/assets/turtle")
    if a.midpoints:
        source_checks(ROOT/"docs/assets/turtle")
        midpoints()
