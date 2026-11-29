"""Resolve a resident's current parent model and write the regular Lab source format."""
import argparse
import json
import os
from pathlib import Path

import numpy as np


def variant_cli(module_path, parent, build, colors=None, rename=None, configure=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    folder = Path(module_path).resolve().parent
    source = folder.parent / parent

    def read(name):
        return json.loads((source / name).read_bytes())

    config = read("character.json")
    quality = read("quality.json")
    inherited = read(quality["provenance"]["palette"])["materials"]
    samples = (source / quality["provenance"]["samples"]).resolve()
    quality["provenance"]["samples"] = Path(os.path.relpath(samples, folder)).as_posix()
    quality["model_builder"] = f"characters.{folder.name}.build_model:build"
    quality["published"] = f"../../docs/assets/{folder.name}"
    if configure:
        configure(config, quality)
    # A variant can walk even when its parent only stands and breathes.
    # Otherwise the parent's gait is inherited along with its rig.
    gait = folder / "rescue_walk.json"
    if gait.exists():
        settings = json.loads(gait.read_bytes())
        config["walk"] = settings["walk"]
        quality["walk"] = settings["quality"]
        quality["motions"]["walk"] = {"clip": config["walk"]["clip"]}
    provenance = {}
    palette = config["model"]["palette"]
    colors = colors or {}
    rename = rename or {}
    missing = colors.keys() - {entry["name"] for entry in palette}
    if missing:
        raise ValueError(f"{folder.name}: unknown palette materials {sorted(missing)}")
    for material in palette:
        name = material["name"]
        if name in colors:
            swatch, shadow, base, light = colors[name].split()
            material.update(shadow=shadow, base=base, light=light)
            provenance[name] = {"method": "adjusted", "source": swatch,
                                "note": "GUILDWARD sprites.js; three tones at the common Lab scale."}
        else:
            provenance[name] = inherited[name]
    for rule in quality["visibility"]:
        rule["label"] = rename.get(rule["label"], rule["label"])
    for rule in quality["loop_visibility"]:
        rule["feature"] = rename.get(rule["feature"], rule["feature"])
    indices = {item["name"]: i for i, item in enumerate(palette, 1)}
    config["measurements"]["visibility"] = {
        r["label"]: {"part": r["part"], "materials": [indices[m] for m in r["materials"]]}
        for r in quality["visibility"]
    }
    out.mkdir(exist_ok=True, parents=True)
    for filename, data in (("character.json", config), ("quality.json", quality),
                           ("palette_provenance.json", {"materials": provenance})):
        content = json.dumps(data, indent=2, ensure_ascii=False)
        (out / filename).write_text(content + "\n", encoding="utf-8")
    materials, parts = build(config)
    np.savez_compressed(out / "materials.npz", slices=materials)
    np.savez_compressed(out / "part_ids.npz", parts=parts)
