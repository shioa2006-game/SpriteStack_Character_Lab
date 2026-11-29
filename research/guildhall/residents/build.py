"""Rebuild the model/neutral or motion stage in a work directory; publish only on request."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys

RESIDENTS = ("hans", "kid", "miner", "elder", "turu")
CHAPTER_TWO = ("fisher", "mitsu", "hiba", "otane", "hanzo", "dan")
GREY_WOLVES = ("rou", "kinu")
PUBLIC = ("idle.png", "idle.gif", "metadata.json", "breathe.png", "breathe.gif", "breathe.json")


def run(module, *args):
    subprocess.run([sys.executable, "-W", "error::RuntimeWarning", "-m", module, *map(str, args)], check=True)


def build(name, stage, work):
    out = work / name
    source = Path("characters") / name
    config = source / "character.json"
    assets = out / "assets"
    public = Path("docs/assets") / name
    if stage == "still":
        run(f"characters.{name}.build_model", "--out", out/"model")
        for filename in ("materials.npz", "part_ids.npz"):
            shutil.copyfile(out/"model"/filename, source/filename)
        if name in CHAPTER_TWO + GREY_WOLVES:
            for filename in ("character.json", "quality.json", "palette_provenance.json"):
                shutil.copyfile(out/"model"/filename, source/filename)
        run("spritestack", "--character", config, "--modes", "idle", "--out", out/"idle")
        run("research.verify_character", "--character", config, "--out", out/"idle",
            "--no-published", "--json", out/"still-check.json")
    elif stage == "motion":
        run("spritestack", "--character", config, "--out", out/"motion")
        run("research.export_loops", "--neutral", out/"idle", "--animated", out/"motion", "--out", assets)
        run("research.adventurers.turntable", assets)
        run("research.verify_loops", "--character", config, "--out", out/"motion", "--published", assets)
        run("research.guildhall.staff.pose_check", "--character", config, "--out", out/"motion")
        if "walk" in json.loads(config.read_bytes()):
            run("research.verify_walk", "--character", config, "--out", out/"motion",
                "--no-published", "--json", out/"walk-check.json")
    elif stage == "publish":
        public.mkdir(exist_ok=True, parents=True)
        walking = "walk" in json.loads(config.read_bytes())
        for filename in PUBLIC + (("walk.png", "walk.gif", "walk.json", "preview.js") if walking else ()):
            shutil.copyfile(assets/filename, public/filename)
        run("research.verify_character", "--character", config, "--out", out/"idle", "--published", public,
            "--json", out/"published-check.json")
        run("research.verify_loops", "--character", config, "--out", out/"motion", "--published", public)
        if walking:
            run("research.verify_walk", "--character", config, "--out", out/"motion",
                "--json", out/"published-walk-check.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("still", "motion", "publish"))
    parser.add_argument("work", type=Path)
    parser.add_argument("--ids", nargs="+", choices=RESIDENTS + CHAPTER_TWO + GREY_WOLVES, default=RESIDENTS)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as executor:
        jobs = [executor.submit(build, name, args.stage, args.work) for name in args.ids]
        for job in jobs:
            job.result()
