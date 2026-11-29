"""Check a flying rig against its floor datum, hinge tracks, screen masks and public sheets."""
import argparse
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

from monsters.bat.build_model import HERE,RIG,build
from monsters.biped import read
from objects.bake import DIRECTIONS
from spritestack.bake import require_margin

def verify(work,public):
    q=read(HERE/"quality.json")
    meta=read(work/"all/metadata.json")
    stats=read(work/"all/measurements.json")
    joints=read(work/"all/joints.json")
    neutral=read(public/"metadata.json")
    assert meta["neutral"]==neutral["neutral"] and neutral["altitude"]["included_in_pixels"]
    assert neutral["camera"]==dict(pitch_deg=24,pixels_per_unit=1.5,base_pivot=[32,57])
    materials,parts,_=build()
    with np.load(HERE/"model.npz") as model:
        assert np.array_equal(model["slices"],materials) and np.array_equal(model["parts"],parts)
    still=Image.open(public/"idle.png").convert("RGBA")
    assert list(DIRECTIONS)==neutral["neutral"]["directions"] and still.size==(512,64)
    assert hashlib.sha256(still.tobytes()).hexdigest()==neutral["neutral"]["rgba_sha256"]
    for mode,layout in meta["animations"].items():
        with Image.open(public/(mode+".png")) as sheet:
            assert read(public/(mode+".json"))["animations"][mode]==layout
            assert hashlib.sha256(sheet.tobytes()).hexdigest()==layout["rgba_sha256"]
            cell=layout["cell"][0];pad=(cell-64)//2;cols=layout["columns"]
            assert layout["rows"]==list(DIRECTIONS) and layout["anchor"]==[32+pad,57+pad]
            assert sheet.mode=="RGBA" and sheet.size==(cell*cols,cell*8)
            for row,d in enumerate(DIRECTIONS):
                canonical=Image.new("RGBA",(cell,cell))
                canonical.paste(still.crop((64*row,0,64*(row+1),64)),(pad,pad))
                frames=[]
                for f,s in enumerate(stats[mode]):
                    tile=sheet.crop((f*cell,row*cell,(f+1)*cell,(row+1)*cell))
                    require_margin(tile,f"{mode}/{d}/{f}")
                    assert min(*tile.getbbox()[:2],cell-tile.getbbox()[2],cell-tile.getbbox()[3])>=q["minimum_margin"]
                    assert s["lowest_z"]>=q["minimum_clearance"] and s["seen"][d]["membrane"]>=q["minimum_membrane_pixels"]
                    assert s["seen"][d]["head"]>0
                    if d in ("S","SW","SE"):
                        assert s["seen"][d]["eyes"]>=q["minimum_front_eye_pixels"]
                    if (mode=="attack" and f in (0,cols-1)) or (mode=="breathe" and f==0):
                        assert tile.tobytes()==canonical.tobytes()
                    frames.append(tile.tobytes())
                assert len(set(frames))==cols-int(mode=="attack")
            with Image.open(public/(mode+".gif")) as gif:
                times=[]
                for f in range(gif.n_frames):
                    gif.seek(f);times.append(gif.info["duration"])
                duration=sum(layout.get("durations_ms",[])) or 1000*cols/layout["fps"]
                assert len(times)==cols and abs(sum(times)-duration)<=5
        motion=joints[mode]
        for side in ("R","L"):
            segments=[("shoulder","elbow"),("elbow","wrist")]
            for i in range(4):
                segments.extend([("wrist",f"rib{i}"),(f"rib{i}",f"digit{i}")])
            for a,b in segments:
                lengths=[np.linalg.norm(np.subtract(t[a+"_"+side],t[b+"_"+side])) for t in motion]
                assert np.ptp(lengths)<1e-7
            if layout["loop"]:
                tip=[t["digit0_"+side] for t in motion]
                assert np.linalg.norm(np.subtract(tip[-1],tip[0])) < q["maximum_loop_tip_step"]
        print(mode,cols,"frames x 8; lowest surface",min(s["lowest_z"] for s in stats[mode]),
              "minimum side membrane",min(s["seen"][d]["membrane"] for s in stats[mode] for d in ("W","E")))
    hover=np.array([j["body"] for j in joints["breathe"]])
    assert np.allclose(hover[:,:2],0) and np.ptp(hover[:,2])<=q["maximum_hover_body_travel"]
    shot=joints["attack"];hit=meta["animations"]["attack"]["phase_names"].index("bite")
    delta=np.subtract(shot[hit]["nose"],shot[0]["nose"])
    assert delta[1]>=q["minimum_dive_forward"] and -delta[2]>=q["minimum_dive_drop"]
    span=lambda j: j["digit0_L"][0]-j["digit0_R"][0]
    assert span(shot[hit+1])-span(shot[hit])>=q["minimum_recovery_span_gain"]
    print("bite displacement XYZ",delta.round(2),"wing span at bite and brake",round(span(shot[hit]),1),round(span(shot[hit+1]),1))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path);p.add_argument("public",type=Path)
    args=p.parse_args();verify(args.work,args.public)
