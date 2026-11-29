"""Generate the independently selectable field monsters in two visual review stages."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil

from research.guildhall.residents.build import run

IDS = ("goblin","raider","snowgob","archer")
FILES = ("character.json","quality.json","materials.npz","part_ids.npz","palette_provenance.json")

def stage(name, step, work):
    src = Path("monsters")/name
    manifest = src/"character.json"
    out = work/name
    public = Path("docs/assets")/name
    if step == "still":
        run(f"monsters.{name}.build_model","--out",out/"model")
        for f in FILES:
            shutil.copyfile(out/"model"/f,src/f)
        run("spritestack","--character",manifest,"--modes","idle","--out",out/"idle")
        run("research.verify_character","--character",manifest,"--out",out/"idle","--no-published",
            "--json",out/"static-check.json")
        return
    if step == "motion":
        run("spritestack","--character",manifest,"--out",out/"all")
        run("research.export_loops","--neutral",out/"idle","--animated",out/"all","--out",out/"assets")
        run("research.adventurers.turntable",out/"assets")
    assets = out/"assets" if step == "motion" else public
    if step == "publish":
        shutil.copytree(out/"assets",public,dirs_exist_ok=True)
        run("research.verify_character","--character",manifest,"--out",out/"idle",
            "--published",public,"--json",out/"published-static.json")
    run("research.verify_walk","--character",manifest,"--out",out/"all","--json",out/(step+"-walk.json"),
        *(["--no-published"] if step == "motion" else []))
    run("research.verify_loops","--character",manifest,"--out",out/"all","--published",assets)
    run("research.guildhall.staff.pose_check","--character",manifest,"--out",out/"all")
    run("research.verify_attack","--character",manifest,"--out",out/"all","--published",assets)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("still","motion","publish"))
    parser.add_argument("work",type=Path)
    parser.add_argument("--ids",nargs="+",choices=IDS,default=IDS)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for job in [pool.submit(stage,n,args.stage,args.work) for n in args.ids]:
            job.result()
