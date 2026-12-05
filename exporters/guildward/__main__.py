"""Export GUILDWARD PNG/JSON sheets from the first-lot recipe."""
import argparse
import json
import platform
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import PIL

from .profile import ORDER, PROJECTION, ROOT, SPEC, source_z
from .sheets import save_clip
from .sources import atlas_clips, biped, quadruped


def write(path, data):
    path.write_bytes((json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode("utf-8"))


def revision(paths):
    return subprocess.check_output(["git", "log", "-1", "--format=%H", "--", *paths], cwd=ROOT,
                                   encoding="ascii").strip()


def selection(assets, requested):
    result = {}
    for asset in assets:
        allowed = ORDER[asset][2]
        modes = [m for m in allowed if requested is None or m in requested]
        if not modes or (requested and set(requested) - set(allowed)):
            raise ValueError(f"{asset} supports {', '.join(allowed)}")
        # Include the target state of a one-shot in partial exports.
        for trigger, terminal in (("attack", "breathe"), ("topple", "fallen"), ("opening", "open")):
            if trigger in modes and terminal not in modes:
                modes.append(terminal)
        result[asset] = [m for m in allowed if m in modes]
    return result


def export(out, assets, requested=None):
    selected = selection(assets, requested)
    if out.exists():
        raise FileExistsError(f"Choose a fresh output directory: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    # Derive provenance from relevant tracked input history so a later data-only
    # delivery commit can reproduce the same manifest.
    inputs = ["characters", "monsters", "objects", "motions", "spritestack", "docs/assets",
              "docs/studies/objects01", "research/objects01", "research/objects01a"]
    source = revision(inputs)
    exporter = revision(["exporters/guildward"])
    manifest = dict(spec=SPEC, source_commit=source, exporter_commit=exporter, exporter_version="0.1.0",
                    recipe="REPRODUCE.md", projection=PROJECTION, assets={})
    with TemporaryDirectory(dir=out.parent, prefix=".gw30-") as scratch:
        staged = Path(scratch)/"gw30"
        (staged/"evidence").mkdir(parents=True)
        for asset, modes in selected.items():
            kind, aliases, _ = ORDER[asset]
            folder = staged/asset
            folder.mkdir()
            if kind == "biped":
                clips = biped(asset, modes, scratch)
            elif kind == "quadruped":
                clips = quadruped(asset, modes)
            else:
                clips = atlas_clips(asset, modes)
            sheets, evidence = {}, {}
            for mode, meta, frames, measurements in clips:
                name = "metadata.json" if mode == "idle" else mode + ".json"
                write(folder/name, save_clip(folder, mode, meta, frames))
                sheets[mode] = [f"{asset}/{mode}.png", f"{asset}/{name}"]
                evidence[mode] = measurements
                print(asset, mode, flush=True)
            manifest["assets"][asset] = dict(game_ids=aliases, source_z_to_model=source_z(asset), sheets=sheets)
            write(staged/"evidence"/(asset+".json"), evidence)
        write(staged/"manifest.json", manifest)
        flags = "" if requested is None else " --motions " + " ".join(requested)
        recipe = (Path(__file__).with_name("recipe.md")).read_text(encoding="utf-8")
        recipe = recipe.replace("{source}", source).replace("{exporter}", exporter)
        recipe = recipe.replace("{assets}", " ".join(assets)).replace("{flags}", flags)
        recipe = recipe.replace("{versions}", f"Python {platform.python_version()}, NumPy {np.__version__}, Pillow {PIL.__version__}")
        (staged/"REPRODUCE.md").write_bytes(recipe.encode("utf-8"))
        staged.rename(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=["gw30"], required=True)
    parser.add_argument("--assets", choices=list(ORDER), default=list(ORDER), nargs="+")
    parser.add_argument("--motions", nargs="+", help="clip names shared by the selected assets")
    parser.add_argument("--out", type=Path, required=True, help="new directory for this manifest and sheets")
    args = parser.parse_args()
    export(args.out.resolve(), args.assets, args.motions)


if __name__ == "__main__":
    main()

