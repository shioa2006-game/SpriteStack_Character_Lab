"""Adapters to the canonical SpriteStack pose volumes, wolf solids and verified object atlas."""
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from research.objects01a.verify_scale import Atlas
from spritestack.bake import bake
from spritestack.character import load_character, read_json
from spritestack.render import fine_parts
from .profile import DIRECTIONS, ROOT
from .sheets import render


def static():
    return {"neutral": {"directions": list(DIRECTIONS), "layout": "1 row, 8 columns"}}


def flight(event):
    f = event["frame"]
    point = np.asarray(event["position_model_xyz"])
    direction = np.asarray(event["direction_model_xyz"])
    count = event["baked_projectile_frames"]
    if count not in (0, 1):
        raise ValueError("Multi-frame flight requires measuring the last baked pose")
    return f + count, (point + event.get("preview_distance", 0) * direction).tolist()


def biped(asset, modes, scratch):
    actor = load_character(ROOT/"characters"/asset/"character.json")
    if actor.config["view"]["directions"] != DIRECTIONS:
        raise ValueError("Character directions differ from the gw30 order")
    if any(k.get("glow") or k.get("burst") for k in actor.motions["attack"]["keys"]):
        raise ValueError("This profile needs an effect pass for this attack")
    equip = actor.config["rig"]["attachments"]
    tracked = {name: actor.parts[name] for name in equip}
    if "bow" in actor.config["attack"]:
        tracked["arrow"] = max(actor.parts.values()) + 1
    idle, idle_samples = render(actor, actor.model, actor.part_ids, actor.source_grid, tracked, {})
    if "idle" in modes:
        yield "idle", static(), [idle], {"attachments": equip, "frames": [idle_samples]}
    active = [mode for mode in modes if mode != "idle"]
    if not active:
        return
    # The common bake owns IK, secondary motion, reslicing, bow and release logic.
    # Its 24-degree PNGs are never sampled. Use its exact 3D output and source-unit markers.
    with TemporaryDirectory(dir=scratch) as temp:
        work = Path(temp)
        bake(actor, work, motions=active)
        animations = read_json(work/"metadata.json")["animations"]
        joints = read_json(work/"joints.json")
        with np.load(work/"posed_slices.npz") as volumes, np.load(work/"posed_part_ids.npz") as owners:
            for mode in active:
                layout = animations[mode]
                if mode == "attack":
                    layout["next"] = "breathe"
                for e in layout.get("events", []):
                    if "baked_projectile_frames" in e:
                        stop, point = flight(e)
                        e.update(handoff_model_xyz=point, handoff_time_ms=sum(layout["durations_ms"][:stop]))
                grid = actor.for_motion(mode).posed_grid
                frames, samples = [], []
                for f, pose in enumerate(joints[mode]):
                    key = f"{mode}_{f:02}"
                    parts = owners[key]
                    keyframe = actor.motions[mode].get("keys", [{}]*layout["columns"])[f]
                    rest = (mode == "attack" and not keyframe) or (mode == "breathe" and
                            keyframe["lean"] == keyframe["lift"] == 0)
                    markers = {}
                    for e in layout.get("events", []):
                        if e["frame"] == f:
                            part = e.get("released_part") or next(
                                (n for n, a in equip.items() if a["marker"] == e["marker"]), "arrow")
                            markers[e["name"]] = (e.get("handoff_model_xyz", e["position_model_xyz"]), tracked[part])
                    if rest:
                        images, seen = idle, idle_samples
                    else:
                        images, seen = render(actor, volumes[key], parts, grid, tracked, markers,
                                              fine_parts(actor, mode))
                    feet = {side: float(grid.origin[2] + grid.spacing[2] *
                                        np.where(parts == actor.parts["boot_"+side])[0].min())
                            for side in ("L", "R")}
                    points = {n: p for n, p in pose.items() if n.startswith(("toe_", "hand_", "arrow_"))
                              or n in {a["marker"] for a in equip.values()}}
                    nearest = {}
                    for name, (point, owner) in markers.items():
                        centers = grid.origin + (np.argwhere(parts == owner)[:, ::-1] + .5) * grid.spacing
                        if not len(centers):
                            raise ValueError(f"{name}: event has no posed geometry")
                        closest = centers[np.linalg.norm(centers - point, axis=1).argmin()]
                        nearest[name] = closest.tolist()
                    frames.append(images)
                    samples.append(dict(points=points, sole_z=feet, views=seen, nearest_event_voxel=nearest))
                yield mode, {"animations": {mode: layout}}, frames, {"frames": samples}


def quadruped(asset, modes):
    folder = ROOT/"monsters"/asset
    spec = read_json(folder/"model.json")
    clips = {"idle": {"keys": [spec["neutral"]]}, **read_json(folder/"motions.json")}
    build = import_module(f"monsters.{asset}.build_model").build
    palette = [[(0, 0, 0)]*3] + [[tuple(bytes.fromhex(c)) for c in row] for row in spec["palette"].values()]
    model = SimpleNamespace(config={"view": {"outline_rgb": read_json(
        ROOT/"characters/gard/character.json")["view"]["outline_rgb"]}},
        palette=np.uint8(palette), shade_groups=np.arange(len(palette)))
    for mode in modes:
        clip = clips[mode]
        layout = {k: v for k, v in clip.items() if k not in ("keys", "cell")}
        meta = static()
        if mode != "idle":
            layout.update(rows=list(DIRECTIONS), columns=len(clip["keys"]), loop=mode != "attack")
            meta = {"animations": {mode: layout}}
        frames, samples = [], []
        for f, key in enumerate(clip["keys"]):
            skin, joints = build(spec, key)
            markers = {}
            if mode == "attack" and layout["phase_names"][f] == "bite":
                # Distal centre of the occupied lower-jaw surface, measured in this very pose.
                vox = np.argwhere(skin.parts == skin.owners["jaw"])[:, ::-1]
                mouth = skin.grid.origin + (vox[vox[:, 1] == vox[:, 1].max()].mean(0) + .5) * skin.grid.spacing
                joints["jaw_front"] = mouth.tolist()
                event = dict(name="bite_impact", frame=f, marker="jaw_front", position_model_xyz=mouth.tolist(),
                             direction_model_xyz=[0, 1, 0], time_ms=sum(layout["durations_ms"][:f]))
                layout.update(events=[event], next="breathe")
                markers["bite_impact"] = (mouth, skin.owners["jaw"])
            imgs, seen = render(model, skin.materials, skin.parts, skin.grid, skin.owners, markers)
            feet = {}
            for name in ("fore_L", "fore_R", "hind_L", "hind_R"):
                z = np.where(skin.parts == skin.owners[name])[0].min()
                feet[name] = float(skin.grid.origin[2] + z*skin.grid.spacing[2])
            frames.append(imgs)
            samples.append(dict(points=joints, sole_z=feet, views=seen))
        yield mode, meta, frames, {"frames": samples}


def atlas_clips(asset, modes):
    atlas = Atlas(ROOT/"docs/studies/objects01/game")
    for mode in modes:
        key = asset + "/" + mode
        meta = read_json(ROOT/"docs/assets"/asset/("metadata.json" if mode == "idle" else mode+".json"))
        layout = meta.get("neutral") or meta["animations"][mode]
        frames = [[atlas.cell(key, d, f) for d in DIRECTIONS] for f in range(layout.get("columns", 1))]
        yield mode, meta, frames, {"atlas_key": key}

