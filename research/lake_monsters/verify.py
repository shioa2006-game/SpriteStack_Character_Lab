"""Validate published frames, real marker positions, material visibility and floor motion."""
import argparse
import hashlib
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

from monsters.biped import ROOT, read
from objects.bake import DIRECTIONS
from research.lake_monsters.build import IDS
from research.verify_character import components
from spritestack.bake import require_margin


def verify(name,work,public):
    folder = ROOT/"monsters"/name
    spec,q = read(folder/"model.json"),read(folder/"quality.json")
    meta = read(work/"all/metadata.json")
    stats = read(work/"all/measurements.json")
    tracks = read(work/"all/joints.json")
    model = import_module(f"monsters.{name}.build_model").build
    skin,_ = model(spec,spec["neutral"])
    with np.load(work/"idle/model.npz") as ref:
        assert np.array_equal(skin.materials,ref["slices"]) and np.array_equal(skin.parts,ref["parts"])
    if public.parent==ROOT/"docs/assets":
        with np.load(folder/"model.npz") as saved:
            assert np.array_equal(saved["slices"],skin.materials) and np.array_equal(saved["parts"],skin.parts)
    still = Image.open(public/"idle.png").convert("RGBA")
    base = read(public/"metadata.json")
    assert base["camera"]==dict(pitch_deg=24,pixels_per_unit=1.5,base_pivot=[32,57])
    assert base["neutral"]==meta["neutral"] and base["neutral"]["directions"]==list(DIRECTIONS)
    assert still.size==(512,64) and base["neutral"]["anchor"]==[32,57]
    assert hashlib.sha256(still.tobytes()).hexdigest()==base["neutral"]["rgba_sha256"]
    with Image.open(public/"idle.gif") as turntable:
        assert turntable.n_frames==len(DIRECTIONS)
    minimum = 99
    eye_tones = [np.frombuffer(bytes.fromhex(c),dtype=np.uint8)
                 for c in spec["palette"][q["front_material"]]]
    for mode,l in meta["animations"].items():
        assert read(public/(mode+".json"))["animations"][mode]==l
        w,h=l["cell"]
        cols=l["columns"]
        pad=(w-64)//2
        assert w==h and l["anchor"]==[32+pad,57+pad] and l["rows"]==list(DIRECTIONS)
        assert l["loop"]==(mode!="attack")
        with Image.open(public/(mode+".png")) as sheet:
            assert sheet.size==(w*cols,h*8) and sheet.mode=="RGBA"
            assert hashlib.sha256(sheet.tobytes()).hexdigest()==l["rgba_sha256"]
            for row,d in enumerate(DIRECTIONS):
                canonical=Image.new("RGBA",(w,h))
                canonical.paste(still.crop((row*64,0,(row+1)*64,64)),(pad,pad))
                frames=[]
                outlines=[]
                for f,s in enumerate(stats[mode]):
                    frame=sheet.crop((f*w,row*h,(f+1)*w,(row+1)*h))
                    require_margin(frame,f"{name}/{mode}/{d}/{f}")
                    left,top,right,bottom=frame.getbbox()
                    minimum=min(minimum,left,top,w-right,h-bottom)
                    if (mode=="breathe" and f==0) or (mode=="attack" and f in (0,cols-1)):
                        assert frame.tobytes()==canonical.tobytes()
                    if d in ("S","SW","SE"):
                        assert s["seen"][d][q["front_material"]]>=q["front_min"]
                    if d=="S":
                        rgb=np.asarray(frame)[:,:,:3]
                        eyes=np.logical_or.reduce([np.all(rgb==tone,axis=2) for tone in eye_tones])
                        assert len(components(eyes[None]))==2, (name,mode,f,"eye surfaces")
                    if "tail_min" in q:
                        assert s["seen"][d]["part_tail"]>=q["tail_min"]
                    assert s["low"][2]==0 if q.get("ground") else s["low"][2]>=q["min_clearance"]
                    frames.append(frame.tobytes())
                    outlines.append(np.asarray(frame)[:,:,3]>0)
                assert len(set(frames))>=cols-1, (mode,d,"frozen frames")
                if l["loop"]:
                    changes=np.count_nonzero(outlines!=np.roll(outlines,1,axis=0),axis=(1,2))
                    assert changes[0]<=1.2*max(changes[1:])+1, (mode,d,"loop seam")
        with Image.open(public/(mode+".gif")) as gif:
            duration=0
            for f in range(gif.n_frames):
                gif.seek(f)
                duration+=gif.info["duration"]
            expected=sum(l["durations_ms"]) if "durations_ms" in l else 1000*cols/l["fps"]
            assert gif.n_frames==cols and abs(expected-duration)<=6
    assert minimum>=q["margin"]
    motion=read(folder/"motions.json")
    attack=tracks["attack"]
    locomotion=meta["animations"]["walk"]["locomotion"]
    phases=meta["animations"]["attack"]["phase_names"]
    if locomotion=="trot":
        bite=phases.index("bite")
        spring=phases.index("spring")
        land=phases.index("land")
        walk=meta["animations"]["walk"]
        contact=walk["contact"]
        step=walk["suggested_forward_per_frame_model_units"]
        assert step==spec["stride"] and contact["diagonal_pairs"]=={"L":["fore_L","hind_R"],"R":["fore_R","hind_L"]}
        max_slide=0
        max_painted=0
        poses=[model(spec,key) for key in motion["walk"]["keys"]]
        for side,pair in contact["diagonal_pairs"].items():
            support=contact["inclusive_stance_cyclic"][side]
            for foot in pair:
                centers=[]
                for f,(skin,joints) in enumerate(poses):
                    sole=np.array(joints[foot])
                    assert (sole[2]==0)==(f in support)
                    vox=np.argwhere(skin.parts==skin.owners[foot])[:,::-1]
                    points=skin.grid.origin+(vox+.5)*skin.grid.spacing
                    assert abs(points[:,2].min()-.25-sole[2])<=.5
                    centers.append(points[points[:,2]==points[:,2].min()].mean(axis=0))
                for f,g in zip(support,support[1:]):
                    advance=np.array([0,step,0])
                    delta=np.array(tracks["walk"][g][foot])-tracks["walk"][f][foot]+advance
                    max_slide=max(max_slide,np.abs(delta).max())
                    max_painted=max(max_painted,np.abs(centers[g]-centers[f]+advance).max())
        assert max_slide<1e-8 and max_painted<q["max_sole_centroid_drift"]
        assert attack[bite]["nose"][1]-attack[0]["nose"][1]>=q["min_bite_reach"]
        for side in ("L","R"):
            fore,hind="fore_"+side,"hind_"+side
            assert all(p[hind]==attack[0][hind] for p in attack[:bite+1])
            assert attack[spring][fore][2]>2 and attack[bite][fore]==attack[land][fore]
            assert attack[bite][fore][2]==0 and attack[land][hind][2]>1
        # The biting silhouette must reach past the idle contour in both rear diagonals.
        with Image.open(public/"attack.png") as sheet:
            for d in ("NW","NE"):
                r=list(DIRECTIONS).index(d)
                cell=meta["animations"]["attack"]["cell"][0]
                boxes=[sheet.crop((cell*i,r*cell,cell*(i+1),(r+1)*cell)).getbbox() for i in (0,bite)]
                edge=0 if d=="NW" else 2
                assert (boxes[1][edge]-boxes[0][edge])*(-1 if d=="NW" else 1)>=q["min_diagonal_extension_px"]
        print(f"four paws: marker drift {max_slide:.3g}, baked sole centroid drift {max_painted:.3g} units")
    elif locomotion=="crawl":
        assert all(s["low"][2]==0 for seq in stats.values() for s in seq)
        walk=tracks["walk"]
        # Frontmost extent, bulk, then trailing rim peak on separate frames.
        assert [int(np.argmax([f[m][1] for f in walk])) for m in ("front","mass","rear")]==q["wave_peak_frames"]
        rest=attack[0]["front"][1]
        assert attack[phases.index("ram")]["front"][1]-rest > q["min_ram_to_crawl_ratio"]*(max(f["front"][1] for f in walk)-rest)
        assert all(s["seen"][d]["shine"]>=1 for s in stats["breathe"] for d in ("S","SW","SE"))
    elif locomotion=="airborne":
        assert base["altitude"]==spec["altitude"] and base["altitude"]["included_in_pixels"]
        assert all(s["tail_tip"][1]<s["center"][1]-q["min_trailing_distance"] for s in tracks["walk"])
        l=meta["animations"]["attack"]
        e,=l["events"]
        f=e["frame"]
        assert l["phase_names"][f]=="release" and e["baked_projectile_frames"]==0
        assert e["time_ms"]==sum(l["durations_ms"][:f]) and e["position_model_xyz"]==attack[f]["outlet"]
        # Measure the actual surface near the published outlet, in model units.
        skin,_=model(spec,motion["attack"]["keys"][f])
        xyz=skin.grid.origin+(np.argwhere(skin.materials>0)[:,::-1]+.5)*skin.grid.spacing
        assert np.linalg.norm(xyz-e["position_model_xyz"],axis=1).min()<.85
        for d,yaw in DIRECTIONS.items():
            assert np.allclose(e["direction_by_row"][d],[np.sin(np.radians(yaw)),np.cos(np.radians(yaw)),0])
        assert max(abs(p["center"][1]) for p in attack)<q["max_release_center_offset"]
        print("water release",f+1,e["time_ms"],e["position_model_xyz"])
    else:
        raise ValueError("unsupported locomotion: "+locomotion)
    print(name,"PASS",8*(1+sum(l["columns"] for l in meta["animations"].values())),
          "cells; minimum transparent margin",minimum,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("--ids",nargs="+",choices=IDS,default=IDS)
    args=parser.parse_args()
    for name in args.ids:
        verify(name,args.work/name,ROOT/"docs/assets"/name)
