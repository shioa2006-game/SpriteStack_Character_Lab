"""Write a Lab biped from a source rig, authored geometry and material overrides."""
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads(path.read_bytes())

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def generate(source, parent, build, configure):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    folder = Path(source).resolve().parent
    base = ROOT/"characters"/parent
    c = read(base/"character.json")
    c.pop("status", None)
    c.pop("comparison_view", None)
    c["view"] = read(ROOT/"characters/gard/character.json")["view"]
    c["walk"]["cell"] = 64
    c["breathe"] = dict(clip="../../motions/breathe.json", cell=64,
                        lift_scale=.86, lean_scale=2.55, head_follow=.06)
    q = dict(version=1, cells=[64], model_builder=f"monsters.{folder.name}.build_model:build",
             published=f"../../docs/assets/{folder.name}", loop_visibility=[])
    q["provenance"] = dict(palette="palette_provenance.json",samples=f"../../characters/{parent}/reference_palette.json")
    provenance = read(base/"palette_provenance.json")["materials"]
    configure(c, q)
    palette = c["model"]["palette"]
    for name, ramp in read(folder/"colors.json").items():
        material = next(m for m in palette if m["name"] == name)
        source_key, shadow, base_color, light = ramp.split()
        material.update(shadow=shadow, base=base_color, light=light)
        provenance[name] = dict(method="adjusted", source=source_key, note="GUILDWARD palette and native-size material contrast")
    q["motions"] = {mode: {"clip": c[mode]["clip"]} for mode in ("walk","breathe","attack")}
    index = {m["name"]: i for i, m in enumerate(palette, 1)}
    c["measurements"]["visibility"] = {
        r["label"]: {"part": r["part"], "materials": [index[n] for n in r["materials"]]}
        for r in q["visibility"]
    }
    out.mkdir(parents=True, exist_ok=True)
    write(out/"character.json", c)
    write(out/"quality.json", q)
    write(out/"palette_provenance.json", {"materials": {m["name"]:provenance[m["name"]] for m in palette}})
    materials, parts = build(c)
    np.savez_compressed(out/"materials.npz", slices=materials)
    np.savez_compressed(out/"part_ids.npz", parts=parts)

def feature(label, part, materials, minimum, directions="all"):
    return dict(label=label, part=part, materials=materials, min_px=minimum, directions=directions)
