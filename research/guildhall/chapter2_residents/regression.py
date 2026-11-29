"""Rebake each parent into a fresh directory and check the intentional Bolo/Dan twin."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import numpy as np
from PIL import Image

from research.guildhall.residents.build import PUBLIC, run


def same_arrays(left, right):
    for filename in ("materials.npz", "part_ids.npz"):
        with np.load(left/filename) as a, np.load(right/filename) as b:
            assert a.files == b.files and all(np.array_equal(a[k], b[k]) for k in a.files), filename


def same_exports(left, right):
    walk = ("walk.png", "walk.gif", "walk.json") if (right/"walk.json").is_file() else ()
    for filename in PUBLIC + walk:
        if filename.endswith(".json"):
            assert json.loads((left/filename).read_bytes()) == json.loads((right/filename).read_bytes()), filename
            continue
        with Image.open(left/filename) as a, Image.open(right/filename) as b:
            assert (a.size, a.n_frames, a.info.get("loop")) == (b.size, b.n_frames, b.info.get("loop")), filename
            for index in range(a.n_frames):
                a.seek(index)
                b.seek(index)
                assert a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes(), (filename, index)
                assert a.info.get("duration") == b.info.get("duration"), (filename, index)


def check_parent(key, work):
    source = Path("characters")/key
    path = work/key
    config = source/"character.json"
    public = Path("docs/assets")/key
    run(f"characters.{key}.build_model", "--out", path/"model")
    same_arrays(source, path/"model")
    for mode in ("idle", "all"):
        run("spritestack", "--character", config, "--modes", mode, "--out", path/mode)
    run("research.verify_character", "--character", config, "--out", path/"idle", "--published", public)
    run("research.verify_loops", "--character", config, "--out", path/"all", "--published", public)
    run("research.guildhall.staff.pose_check", "--character", config, "--out", path/"all")
    run("research.export_loops", "--neutral", path/"idle", "--animated", path/"all", "--out", path/"assets")
    run("research.adventurers.turntable", path/"assets")
    same_exports(path/"assets", public)
    print(key, "parent volumes and public sheets, GIFs and metadata match", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    same_arrays(Path("characters/miner"), Path("characters/dan"))
    models = [json.loads((Path("characters")/name/"character.json").read_bytes())
              for name in ("miner", "dan")]
    assert models[0] == models[1], "Bolo/Dan model manifests differ"
    same_exports(Path("docs/assets/miner"), Path("docs/assets/dan"))
    print("Bolo/Dan match in model, rig, view, timing and all published poses", flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(check_parent, k, args.work) for k in ("hans", "kid", "elder", "turu", "tonbo", "miner")]
        for job in jobs:
            job.result()
