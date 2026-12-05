"""Adapt the original pose solvers to the formal camera, in foot-relative model units."""
from dataclasses import replace

import numpy as np
from PIL import Image

from spritestack.bake import add_glint, attack_events, check_attachment, release_attachments
from spritestack.bow import pose_bow, unstrung
from spritestack.character import load_character, read_json
from spritestack.effects import crystal_burst
from spritestack.render import fine_parts, reslice
from spritestack.rig import Biped, transform
from spritestack.secondary import Secondary
from ..profile import DIRECTIONS, ROOT
from ..sheets import render
from ..sources import flight, static


def coords(point, scale=1):
    return (np.asarray(point) * scale).round(7).tolist()


def bounds(parts, grid, scale, owner=None):
    indices = np.argwhere(parts > 0 if owner is None else parts == owner)[:, ::-1]
    return [coords(grid.origin + i * grid.spacing, scale)
            for i in (indices.min(0), indices.max(0) + 1)]


def source_meta(asset, mode):
    return read_json(ROOT/"docs/assets"/asset/("metadata.json" if mode == "idle" else mode + ".json"))


def glow_pass(actor, key):
    def shade(frame, materials, owners):
        settings = actor.config["attack"]
        mask = np.isin(materials, settings["glow_materials"])
        if name := settings.get("glow_part"):
            mask &= owners == actor.parts[name]
        rgba = np.array(frame)
        gain = key["glow"]
        rgba[mask, :3] = np.rint((1-gain)*rgba[mask, :3] + gain*np.asarray(settings.get("glow_rgb", 255)))
        if key.get("glint"):
            add_glint(rgba, mask)
        return Image.fromarray(rgba)
    return shade


def pose_clip(actor, rig, mode):
    clip = actor.motions[mode]
    body = actor.for_motion(mode)
    poses = [rig.pose(mode, i) for i in range(len(clip["poses"]))]
    for joints, matrices in poses:
        check_attachment(rig, joints, matrices)
    bow = actor.config[mode].get("bow")
    source = unstrung(body, bow) if bow else body
    if mode == "attack":
        release_attachments(clip, poses, rig, DIRECTIONS)
    if actor.config[mode].get("secondary") or actor.config[mode].get("follow_cloth"):
        secondary = Secondary(source, rig.walk_clip if mode == "walk" else clip, rig.rest, mode=mode)
        volumes = secondary.pose_volumes(source, [m for _, m in poses])
    else:
        volumes = [reslice(source, matrices) for _, matrices in poses]
    if bow:
        pose_bow(body, poses, volumes)
    for f, ((joints, matrices), (volume, parts)) in enumerate(zip(poses, volumes, strict=True)):
        key = clip.get("keys", [{}]*len(poses))[f]
        if key.get("burst"):
            crystal_burst(body, actor.config[mode]["burst"], key, joints, volume, parts,
                          max(actor.parts.values()) + 1 + int(bool(bow)))
        yield joints, matrices, volume, parts, body.posed_grid, key


def biped(asset, modes, scale):
    folder = "monsters" if (ROOT/"monsters"/asset/"character.json").exists() else "characters"
    actor = load_character(ROOT/folder/asset/"character.json")
    rig = Biped(actor)
    def scaled(grid):
        return replace(grid, origin=grid.origin*scale, spacing=grid.spacing*scale)
    idle, _ = render(actor, actor.model, actor.part_ids, scaled(actor.source_grid), {}, {})
    geometry = dict(bounds_xyz=bounds(actor.part_ids, actor.source_grid, scale),
                    head_top_z=bounds(actor.part_ids, actor.source_grid, scale, actor.parts["head"])[1][2])
    chest = bounds(actor.part_ids, actor.source_grid, scale, actor.parts["chest"])
    reference = {"rico":24, "gard":29, "tobi":27}
    geometry.update(body_half_width=(5.5*scale if asset in reference else (chest[1][0]-chest[0][0])/2),
                    body_height=reference.get(asset, geometry["head_top_z"]/scale)*scale,
                    shadow_radii_xy=coords([7,3], scale),
                    hp_xyz=[0,0,geometry["head_top_z"]], hit_fx_xyz=coords(np.mean(chest, axis=0)))
    geometry["equipment"] = {name:dict(hand=info["hand"],marker=info["marker"],
                                     bounds_xyz=bounds(actor.part_ids,actor.source_grid,scale,actor.parts[name]))
                             for name,info in rig.attachments.items()}
    extension = ROOT/folder/asset/"gw30.json"
    authored = read_json(extension) if extension.exists() else {}
    def sockets(joints, matrices):
        points = {n:coords(p, scale) for n,p in joints.items()}
        if asset == "rico":
            points["belt_hook"] = coords(transform(matrices["pelvis"], np.array([-3.43,2.33,7.14])),scale)
            points["rope_grip"] = points["hand_R"]
        return points
    for mode in modes:
        if mode == "idle":
            meta = static()
            meta.update(geometry=geometry, placement=dict(occupied_tiles=[[0,0]],points_xyz=sockets(*rig.pose("rest",0))))
            yield mode, meta, [idle]
            continue
        layout = source_meta(asset, mode)["animations"][mode]
        frames, tracks, feet = [], [], []
        for joints, matrices, volume, parts, grid, key in pose_clip(actor, rig, mode):
            rest = (mode == "attack" and not key) or (mode == "breathe" and key["lean"] == key["lift"] == 0)
            images = idle if rest else render(actor, volume, parts, scaled(grid), {}, {}, fine_parts(actor,mode),
                        shade_frame=glow_pass(actor,key) if key.get("glow") else None)[0]
            frames.append(images)
            tracks.append(sockets(joints, matrices))
            for event in authored.get("events",[]):
                if mode=="attack" and len(tracks)-1==event["frame"]:
                    centers = grid.origin + (np.argwhere(parts==actor.parts[event["part"]])[:,::-1]+.5)*grid.spacing
                    marker = joints[event["guide"]]
                    tracks[-1][event["marker"]] = coords(centers[np.linalg.norm(centers-marker,axis=1).argmin()],scale)
            feet.append({s:bounds(parts, grid, scale, actor.parts["boot_"+s])[0][2] for s in ("L","R")})
        if mode == "walk":
            layout["suggested_forward_per_frame_model_units"] = round(rig.walk_clip["forward_each_frame"]*scale, 8)
        if mode == "attack":
            clip = actor.motions[mode]
            if authored.get("events"):
                events = []
                for definition in authored["events"]:
                    f = definition["frame"]
                    tracks[f-1][definition["marker"]] = tracks[f-1][definition["guide"]]
                    events.append({k:v for k,v in definition.items() if k not in ("guide","part")})
                clip = dict(clip,events=events)
            events = attack_events(clip, tracks, DIRECTIONS)
            for event in events:
                if "preview_distance" in event:
                    event["preview_distance"] *= scale
                if "baked_projectile_frames" in event:
                    stop, point = flight(event)
                    event.update(handoff_model_xyz=coords(point), handoff_time_ms=sum(layout["durations_ms"][:stop]))
                if "rearm_frame" in event:
                    event["rearm_time_ms"] = sum(layout["durations_ms"][:event["rearm_frame"]])
            layout.update(events=events, next="breathe")
            if box := layout.get("posed_volume"):
                for field in ("origin_xyz","limit_xyz","voxel_size"):
                    box[field] = coords(box[field], scale)
        layout.update(points_xyz_by_frame=tracks, sole_z_by_frame=feet)
        yield mode, dict(animations={mode:layout},geometry=geometry), frames
