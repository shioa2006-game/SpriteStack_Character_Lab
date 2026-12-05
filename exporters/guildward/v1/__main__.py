"""Build the seven formal lots from the pinned order; --batch selects one complete lot."""
import argparse
import hashlib
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from pathlib import Path
import platform
from tempfile import TemporaryDirectory

import numpy as np
import PIL
from PIL import Image

from spritestack.character import read_json
from ..__main__ import revision, write
from ..profile import PROJECTION, ROOT
from .export import export_asset
from .objects import layout
from .order import ASSETS, BATCHES, HERE, ORDER, clips, gain, scale

VERSION = "1.0.0"
ORDER_COMMIT = "9aa28bfbe85e1eb8c3e3181b9178b8e95f4576c2"


def sync_coats(work):
    for mode in clips(ASSETS["boar"]):
        paths = [work/n/("metadata.json" if mode=="idle" else mode+".json") for n in ("boar","boarbare")]
        records = [read_json(p) for p in paths]
        layouts = [layout(m,mode) for m in records]
        anchor = np.max([d["anchor"] for d in layouts],axis=0)
        extent = np.max([np.subtract(d["cell"],d["anchor"]) for d in layouts],axis=0)
        size = anchor+extent
        for path,meta,data in zip(paths,records,layouts):
            w,h = data["cell"]
            if [w,h]==size.tolist() and data["anchor"]==anchor.tolist():
                continue
            cols,rows = (data["columns"],8) if "columns" in data else (8,1)
            png = path.with_name(mode+".png")
            sheet = Image.new("RGBA",(size[0]*cols,size[1]*rows))
            with Image.open(png) as original:
                for row in range(rows):
                    for col in range(cols):
                        tile=original.crop((col*w,row*h,(col+1)*w,(row+1)*h))
                        sheet.paste(tile,tuple(size*[col,row]+anchor-data["anchor"]))
            data.update(cell=size.tolist(),anchor=anchor.tolist(),rgba_sha256=hashlib.sha256(sheet.tobytes()).hexdigest())
            meta["camera"]["base_pivot"]=anchor.tolist()
            sheet.save(png)
            write(path,meta)


def manifest(batch):
    source = revision(["objects","monsters","characters","motions","spritestack","docs/assets","docs/studies","guildward-lab/gw30"])
    exporter = revision(["exporters/guildward"])
    assets = {}
    for name,spec in ASSETS.items():
        if spec["batch"]!=batch:
            continue
        sheets = {m:[f"{name}/{m}.png",f"{name}/"+("metadata.json" if m=="idle" else m+".json")] for m in clips(spec)}
        assets[name] = dict(game_ids=spec["game_ids"],bake_scale=scale(spec),source_z_to_model=gain(spec),
                            source=spec.get("source") or f"objects/{name}/build_model.py",work=spec["work"],sheets=sheets)
        if spec.get("atlas"):
            assets[name]["atlas"]=spec["atlas"]
    return dict(spec=ORDER["spec"],batch=batch,source_commit=source,exporter_commit=exporter,exporter_version=VERSION,
                order_commit=ORDER_COMMIT,game_commit=ORDER["game_commit"],runtime_scale=1,recipe="REPRODUCE.md",
                projection=PROJECTION,dependencies=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),
                assets=assets)


def write_receipt(work,b,spec):
    write(work/"manifest.json",spec)
    recipe=f"""# 第{b}便の再生成

SpriteStack のコミット `{spec["exporter_commit"]}` をチェックアウトし、リポジトリのルートから次を実行する。
原型・アトラスを含む入力ツリーの版は `{spec["source_commit"]}`。発注は GUILDWARD `{ORDER_COMMIT}` の JSON を同梱した。
Python {platform.python_version()}、NumPy {np.__version__}、Pillow {PIL.__version__}。

```powershell
.\\.venv\\Scripts\\python.exe -m exporters.guildward.v1 --batch {b} --out .phase1/rebuild-gw09
.\\.venv\\Scripts\\python.exe -m research.gw09.verify .phase1/rebuild-gw09 --batch {b}
```

各便の manifest の sheets から PNG と JSON を相対参照する。全便を再生成するときは --batch を省く。
"""
    (work/"REPRODUCE.md").write_bytes(recipe.encode("utf8"))


def build(root, batches, jobs):
    root.mkdir(parents=True,exist_ok=True)
    for b in batches:
        target=root/BATCHES[b-1]
        if target.exists():
            raise FileExistsError(f"Choose a fresh destination for batch {b}: {target}")
        spec=manifest(b)
        with TemporaryDirectory(dir=root,prefix=".gw-stage-") as temp:
            work=Path(temp)/"batch"
            work.mkdir()
            with ProcessPoolExecutor(max_workers=jobs) as pool:
                list(pool.map(export_asset,repeat(work),spec["assets"]))
            if b==5:
                sync_coats(work)
            write_receipt(work,b,spec)
            work.rename(target)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="delivery root; selected batch directories must be new")
    parser.add_argument("--batch",type=int,choices=range(1,8),nargs="+",default=list(range(1,8)))
    parser.add_argument("--jobs",type=int,default=4)
    args=parser.parse_args()
    build(args.out.resolve(),args.batch,args.jobs)
