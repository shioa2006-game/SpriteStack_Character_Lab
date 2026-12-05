"""Rebuild only the four first-lot public objects and apply the existing 24-degree checks."""
import argparse
from dataclasses import replace
from importlib import import_module
from pathlib import Path

from objects.bake import bake, load
from research import verify_objects as checks
from exporters.guildward.profile import ORDER, ROOT
from spritestack.character import read_json


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    for asset, (kind, _, _) in ORDER.items():
        if kind != "atlas":
            continue
        folder = ROOT/"objects"/asset
        model = load(folder)
        q = read_json(folder/"quality.json")
        rebuilt = import_module(f"objects.{asset}.build_model").build(model.spec)
        checks.same(rebuilt.materials, model.model, asset+" materials")
        checks.same(rebuilt.parts, model.part_ids, asset+" parts")
        bake(replace(model, model=rebuilt.materials, part_ids=rebuilt.parts), out/asset)
        public = ROOT/"docs/assets"/asset
        checks.compare_files(out/asset, public)
        frames, count, margin = checks.read_frames(public, model, q)
        checks.check_art(model, q, frames)
        checks.check_support(model, q)
        if "platform" in q:
            checks.check_platform(model, q["platform"])
        if "hinge" in q or "toppling" in q:
            checks.check_sweep(model, q)
        if "rolling" in q:
            checks.check_roll(model, q["rolling"], frames)
        if "module" in q:
            checks.check_module(model, q["module"], frames)
        print(asset, count, "cells, margin", margin, "PASS", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    main(p.parse_args().out)
