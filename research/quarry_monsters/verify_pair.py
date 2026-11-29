"""Compare the stone/ice source geometry, world tracks, timings and all rendered silhouettes."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from monsters.biped import ROOT,read

def verify(work):
    base,ice=("golem","icegolem")
    configs=[]
    for name in (base,ice):
        c=read(ROOT/"monsters"/name/"character.json")
        palette=c["model"].pop("palette")
        configs.append((c,[(p["name"],p["group"]) for p in palette]))
    assert configs[0]==configs[1]
    for filename,key in (("materials.npz","slices"),("part_ids.npz","parts")):
        with np.load(ROOT/"monsters"/base/filename) as a,np.load(ROOT/"monsters"/ice/filename) as b:
            assert np.array_equal(a[key],b[key])
    joints=read(work/base/"all/joints.json")
    assert joints==read(work/ice/"all/joints.json")
    for mode in ("idle","breathe","walk","attack"):
        layouts=[]
        for name in (base,ice):
            public=ROOT/"docs/assets"/name
            meta=read(public/("metadata.json" if mode=="idle" else mode+".json"))
            layout=meta["neutral"] if mode=="idle" else meta["animations"][mode]
            layout.pop("rgba_sha256",None)
            layouts.append(layout)
        assert layouts[0]==layouts[1]
        with Image.open(ROOT/"docs/assets"/base/(mode+".png")) as a,Image.open(ROOT/"docs/assets"/ice/(mode+".png")) as b:
            assert a.size==b.size and a.getchannel("A").tobytes()==b.getchannel("A").tobytes()
            assert a.convert("RGB").tobytes()!=b.convert("RGB").tobytes()
    punch=read(ROOT/"docs/assets/golem/attack.json")["animations"]["attack"]
    i=punch["phase_names"].index("impact")
    assert joints["attack"][i]["knuckle"][1]>=14
    print("PASS shared geometry, poses, events, timing and 8-direction alpha masks")
    print("knuckle impact XYZ",np.array(joints["attack"][i]["knuckle"]).round(2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    verify(p.parse_args().work)
