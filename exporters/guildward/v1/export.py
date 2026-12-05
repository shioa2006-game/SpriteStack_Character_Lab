"""Produce one complete asset in a private staging directory."""
from copy import deepcopy
import hashlib
from pathlib import Path

from ..__main__ import write
from ..profile import DIRECTIONS, ROOT
from ..sheets import save_clip
from .actors import biped
from .order import ASSETS, clips, gain, scale


def encode(folder, name, clip, meta, frames):
    meta = save_clip(folder, clip, meta, frames)
    spec = ASSETS[name]
    if ("animations" in meta and clip in meta["animations"]) != (clip in spec["motions"]):
        raise ValueError(f"{name}/{clip}: layout disagrees with order")
    if clip in spec["motions"]:
        layout = meta["animations"][clip]
        if not layout["loop"] and "next" not in layout:
            if clip == "attack":
                layout["next"] = "breathe"
            else:
                layout["hold_last"] = True
    meta.update(spec="gw-render/1.0",asset_id=name,clip=clip,bake_scale=scale(spec),source_z_to_model=gain(spec))
    write(folder/("metadata.json" if clip=="idle" else clip+".json"),meta)


def export_asset(root, name):
    spec = ASSETS[name]
    modes = clips(spec)
    folder = Path(root)/name
    folder.mkdir(parents=True,exist_ok=False)
    source = spec.get("source") or ""
    if name == "wolf":
        from .objects import lab_clip
        stream = (lab_clip(name,m) for m in modes)
    elif source.startswith("characters/") or (ROOT/"monsters"/name/"character.json").exists():
        stream = biped(name,modes,scale(spec))
    elif source.startswith("monsters/"):
        from .creatures import creature
        stream = creature(name,modes)
    else:
        from .objects import object_clips
        stream = object_clips(spec)
    for clip, meta, frames in stream:
        encode(folder,name,clip,meta,frames)
    print(f"{name} ({len(modes)})",flush=True)
