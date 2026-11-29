"""Guard the shared goblin body, motion and silhouette across all three palettes."""
import json
from pathlib import Path

import numpy as np
from PIL import Image


def read_config(name):
    config = json.loads((Path("monsters")/name/"character.json").read_bytes())
    palette = config["model"].pop("palette")
    return config, [(m["name"],m["group"]) for m in palette]


def check():
    base = "goblin"
    for name in ("raider","snowgob"):
        assert read_config(base) == read_config(name), (name,"shared rig, motion, materials")
        for file,key in (("materials.npz","slices"),("part_ids.npz","parts")):
            with np.load(Path("monsters")/name/file) as actual, np.load(Path("monsters")/base/file) as ref:
                assert np.array_equal(ref[key],actual[key]), (name,file)
        for mode in ("idle","breathe","walk","attack"):
            public = Path("docs/assets")
            with Image.open(public/base/(mode+".png")) as a, Image.open(public/name/(mode+".png")) as b:
                assert a.size == b.size and a.getchannel("A").tobytes()==b.getchannel("A").tobytes(), (name,mode)
                assert a.convert("RGB").tobytes()!=b.convert("RGB").tobytes(), (name,"missing palette",mode)
        print(name,"matches goblin geometry, joints, clips and all published silhouettes")


if __name__ == "__main__":
    check()
