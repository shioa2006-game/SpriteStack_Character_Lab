"""Accept the gw-render-lab/0.1 first lot; compare decoded pixels and parsed metadata."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from exporters.guildward.profile import DENSITY, DIRECTIONS, ORDER, ROOT, project
from research.objects01a.verify_scale import Atlas, handoff
from research.verify_objects import check, check_platform, same
from objects.bake import load
from spritestack.character import read_json
from .spatial import measure_actor


class Clip:
    def __init__(self, root, asset, mode):
        folder = root/asset
        self.meta = read_json(folder/("metadata.json" if mode == "idle" else mode+".json"))
        self.moving = "neutral" not in self.meta
        self.layout = self.meta["animations"][mode] if self.moving else self.meta["neutral"]
        self.cell = self.layout["cell"]
        self.anchor = self.layout["anchor"]
        self.count = self.layout.get("columns", 1)
        with Image.open(folder/(mode+".png")) as image:
            check(image.mode == "RGBA" and image.format == "PNG", f"{asset}/{mode} RGBA PNG")
            self.image = image.copy()

    def frame(self, direction, f=0):
        row = list(DIRECTIONS).index(direction)
        w, h = self.cell
        x, y = (f*w, row*h) if self.moving else (row*w, 0)
        return self.image.crop((x, y, x+w, y+h))

    def trimmed(self, direction, f=0):
        frame = self.frame(direction, f % self.count)
        box = frame.getbbox()
        return frame.crop(box), tuple(np.array(box[:2]) - self.anchor)


def aligned(a, b, label):
    same(a[0], b[0], label+" RGBA")
    check(tuple(a[1]) == tuple(b[1]), label+" anchor offset")


def compare_builds(root, other):
    kinds = (".png", ".json")
    def files(base):
        return {p.relative_to(base) for p in base.rglob("*")
                if p.suffix in kinds and p.relative_to(base).parts[0] != "review"}
    same(sorted(files(root)), sorted(files(other)), "rebuild file list")
    for name in sorted(files(root)):
        if name.suffix == ".png":
            with Image.open(root/name) as a, Image.open(other/name) as b:
                check(a.mode == b.mode == "RGBA", str(name))
                same(a, b, str(name))
        else:
            check(read_json(root/name) == read_json(other/name), f"rebuild {name}")
    print("PASS independent RGBA / normalized JSON", len(files(root)), "files")


def sheet(root, asset, mode, c, atlas):
    label = asset+"/"+mode
    layout, meta = c.layout, c.meta
    n, (w, h) = c.count, c.cell
    check(list(DIRECTIONS) == layout["rows" if c.moving else "directions"], label+" direction order")
    check(meta["camera_yaw_deg"] == DIRECTIONS and meta["camera"]["pitch_deg"] == 30 and
          abs(meta["camera"]["pixels_per_unit"] - 32/(14*np.sqrt(2))) < 1e-12 and
          meta["camera"]["base_pivot"] == c.anchor, label+" camera")
    check(all(type(a) is int and 0 <= a < b for a, b in zip(c.anchor, c.cell)), label+" anchor")
    check(c.image.size == ((w*n, h*8) if c.moving else (w*8, h)), label+" sheet size")
    check(hashlib.sha256(c.image.tobytes()).hexdigest() == layout["rgba_sha256"], label+" RGBA hash")
    baseline = Clip(ROOT/"docs/assets", asset, mode)
    check(c.moving == baseline.moving and c.count == baseline.count, label+" state or clip")
    for key in ("phase_names", "poses", "durations_ms", "fps", "loop", "contact",
                "suggested_forward_per_frame_model_units", "floor_adjustment_z", "angles_deg",
                "bounds_xyz_by_frame", "next", "locomotion"):
        if key in baseline.layout:
            check(layout[key] == baseline.layout[key], label+" "+key)
    for key in ("geometry", "placement", "rotation", "module", "state"):
        if key in baseline.meta:
            check(meta[key] == baseline.meta[key], label+" "+key)
    if c.moving:
        times = layout.get("durations_ms") or [1000/layout["fps"]]*n
        check(len(times) == n and np.all(np.isfinite(times)) and min(times) > 0, label+" timing")
        next_state = layout.get("next")
        check((not next_state and not layout.get("hold_last")) if layout["loop"] else
              bool(next_state) != bool(layout.get("hold_last")), label+" terminal")
        if next_state:
            check((root/asset/(next_state+".png")).is_file(), label+" terminal target")
    margin = max(w, h)
    for d in DIRECTIONS:
        for f in range(n):
            im = c.frame(d, f)
            box = im.getbbox()
            check(box is not None, f"{label}/{d}/{f} empty")
            margin = min(margin, box[0], box[1], w-box[2], h-box[3])
            if ORDER[asset][0] == "atlas":
                aligned(c.trimmed(d, f), atlas.cell(label, d, f), f"{label}/{d}/{f}")
    check(margin >= 1, label+" clipped")
    return dict(cell=c.cell, anchor=c.anchor, frames=n, margin=margin, pixels=8*n,
                png=(root/asset/(mode+".png")).stat().st_size,
                json=(root/asset/("metadata.json" if mode == "idle" else mode+".json")).stat().st_size,
                rgba=c.image.width*c.image.height*4)


def support():
    m = load(ROOT/"objects/wooden_crate")
    check_platform(m, read_json(ROOT/"objects/wooden_crate/quality.json")["platform"])
    # Independent world camera from ASSET_RENDERING_SPEC; rotate model into world just once.
    largest = 0
    for k in range(8):
        t = np.radians(-45*(1+k))
        world = 16*np.sqrt(2)*np.array([[np.cos(t), np.sin(t)], [-.5*np.sin(t), .5*np.cos(t)]])
        for h in (2, 0, 6, 4):
            angle = np.radians(-45*h)
            rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
            d = list(DIRECTIONS)[(1+k-h) % 8]
            for xyz in ([0,0,0], [0,0,8], [0,0,16], [6.5,6.5,8], [-6.5,6.5,16], [3,5,0]):
                x,y,z = xyz
                reference = world @ (rotation @ [x,y] / 14) - [0,z]
                largest = max(largest, np.max(abs(np.rint(reference) - np.rint(project(xyz, d)))))
    check(largest <= 1 and list(DIRECTIONS)[(1-2)%8] == "SE", "world camera/feet")
    for d in DIRECTIONS:
        same(project([0,0,8], d), [0,-8], d+" crate tread")
        same(project([0,0,16], d), [0,-16], d+" two crates")
    corners = [[x,y,0] for x in (-7,7) for y in (-7,7)]
    check(np.allclose(np.ptp(project(corners,"SW"), axis=0), [32,16]), "diagonal tile")
    return int(largest)


def actor_checks(root, asset, clips):
    data = read_json(root/"evidence"/(asset+".json"))
    for d in DIRECTIONS:
        for mode, f in (("breathe", 0), ("attack", 0), ("attack", -1)):
            aligned(clips["idle"].trimmed(d), clips[mode].trimmed(d, f), f"{asset}/{mode}/{d} ready")
    walk = clips["walk"].layout
    contact = walk["contact"]
    for side, stance in contact["inclusive_stance_cyclic"].items():
        names = contact.get("diagonal_pairs", {}).get(side, [contact["sole_markers"][side]])
        for name in names:
            points = []
            for j, f in enumerate(stance):
                row = data["walk"]["frames"][f]
                p = np.array(row["points"][name]) + [0,j*walk["suggested_forward_per_frame_model_units"],0]
                check(abs(p[2]) < 1e-8 and row["sole_z"].get(side, row["sole_z"].get(name)) == 0,
                      f"{asset}/{name}/{f} contact")
                points.append(p)
            for d in DIRECTIONS:
                check(abs(np.ptp(project(points, d), axis=0)).max() < 1e-6, asset+" stance drift")
    events = clips["attack"].layout["events"]
    e, = events
    name, f, time, total = {
        "rico": ("arrow_release",5,360,590), "gard": ("hammer_impact",5,540,960),
        "tobi": ("bomb_release",5,470,920), "wolf": ("bite_impact",4,330,675)
    }[asset]
    times = clips["attack"].layout["durations_ms"]
    check((e["name"], e["frame"], e["time_ms"], sum(times)) == (name, f, time, total) and
          time == sum(times[:f]) and clips["attack"].layout["next"] == "breathe", asset+" event")
    row = data["attack"]["frames"][f]
    same(e["position_model_xyz"], row["points"][e["marker"]], asset+" marker")
    if asset == "wolf":
        check(clips["attack"].layout["phase_names"][f] == "bite" and
              row["points"]["nose"][1] == max(x["points"]["nose"][1] for x in data["attack"]["frames"]),
              "bite at maximum reach")
    else:
        base, = Clip(ROOT/"docs/assets",asset,"attack").layout["events"]
        check(all(v == e[k] for k,v in base.items()), asset+" source event")
    point_error = {}
    if "handoff_time_ms" in e:
        item = "arrow" if asset == "rico" else "bomb"
        check(e["baked_projectile_frames"] == 1 and
              e["handoff_time_ms"] == sum(times[:f+1]) == (400 if asset == "rico" else 530),
              asset+" baked interval")
        check(np.allclose(e["handoff_model_xyz"], np.array(e["position_model_xyz"]) +
                          (18 if asset == "tobi" else 0)*np.array(e["direction_model_xyz"])), asset+" handoff")
        rows = data["attack"]["frames"]
        for d in DIRECTIONS:
            # A foreground body may hide the item. The nearest posed voxel checks the same
            # point independently of visibility; the ID buffer measures visible pixels separately.
            voxel = row["nearest_event_voxel"][name]
            point_error[d] = int(abs(np.rint(project(voxel,d))-np.rint(project(e["handoff_model_xyz"],d))).max())
            check(point_error[d] <= 1, asset+"/"+d+" handoff voxel")
            raster = row["views"][d]["marker_to_visible_part_px"][name]
            check(raster is not None and raster <= 1, asset+"/"+d+" handoff raster")
            check(rows[f+1]["views"][d]["visible_px"][item] == 0, asset+" projectile ownership")
            if asset == "tobi":
                check(rows[7]["views"][d]["visible_px"][item] == 0 and e["rearm_frame"] == 8, "next bomb")
        if asset == "tobi":
            check(any(rows[8]["views"][d]["visible_px"][item] for d in DIRECTIONS), "next bomb drawn")
    return dict(event=name, frame=f, time_ms=time, point=e["position_model_xyz"],
                handoff=e.get("handoff_model_xyz"), handoff_ms=e.get("handoff_time_ms"),
                handoff_voxel_delta_px=point_error, spatial=measure_actor(asset, clips, data))


def verify(root, stage_a=False):
    manifest = read_json(root/"manifest.json")
    assets = manifest["assets"]
    expected = list(ORDER)[:3] if stage_a else list(ORDER)
    check(set(assets) == set(expected) and manifest["spec"] == "gw-render-lab/0.1", "first-lot manifest")
    check(manifest["projection"] == dict(id="gw30", pitch_deg=30, tile_model=14, step_model=8,
          diagonal_tile_px=[32,16], step_px=8) and (root/manifest["recipe"]).is_file(), "profile and recipe")
    atlas = Atlas(ROOT/"docs/studies/objects01/game")
    results = dict(world_support_error_px=support(), sheets={}, attacks={})
    for asset in expected:
        entry = assets[asset]
        check(entry["game_ids"] == ORDER[asset][1], asset+" game IDs")
        g = 8/14 if asset in ("boulder","treasure_chest","stone_pillar") else 1
        check(entry["source_z_to_model"] == g, asset+" g")
        check(set(entry["sheets"]) == set(ORDER[asset][2]), asset+" sheet set")
        clips = {}
        for mode, paths in entry["sheets"].items():
            check(paths == [f"{asset}/{mode}.png", asset+"/"+("metadata" if mode == "idle" else mode)+".json"],
                  asset+" relative paths")
            c = clips[mode] = Clip(root, asset, mode)
            results["sheets"][asset+"/"+mode] = sheet(root, asset, mode, c, atlas)
        if ORDER[asset][0] != "atlas":
            results["attacks"][asset] = actor_checks(root, asset, clips)
        for moving, start, end in (("topple","idle","fallen"), ("opening","idle","open"), ("roll","idle",None)):
            if moving in clips:
                for d in DIRECTIONS:
                    aligned(clips[moving].trimmed(d), clips[start].trimmed(d), asset+" first")
                    if end:
                        aligned(clips[moving].trimmed(d,-1), clips[end].trimmed(d), asset+" last")
        if asset == "stone_pillar":
            places = np.array(clips["fallen"].meta["placement"]["support_centers_xyz"])
            same(places*[1,1,g], [[0,14,8],[0,28,8],[0,42,8]], "beam centres")
            results["beam_min_iou"] = handoff(atlas, asset, 30, DENSITY, places)
            same(clips["topple"].meta["rotation"]["pivot_xyz"], [0,7,0], "pillar pivot")
            check(sum(clips["topple"].layout["durations_ms"]) == 600, "topple timing")
        if asset == "boulder":
            same(clips["roll"].layout["angles_deg"], np.arange(0,360,30), "roll phase")
            check(all(box[0][2] == 0 for box in clips["roll"].layout["bounds_xyz_by_frame"]), "roll floor")
        if asset == "treasure_chest":
            check(sum(clips["opening"].layout["durations_ms"]) == 500 and
                  clips["opening"].layout["angles_deg"][-1] == 104, "lid")
    print("PASS", len(expected), "assets,", len(results["sheets"]), "sheets,",
          sum(item["pixels"] for item in results["sheets"].values()), "cells")
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--compare", type=Path)
    p.add_argument("--stage-a", action="store_true")
    p.add_argument("--report", type=Path)
    args = p.parse_args()
    report = verify(args.root, args.stage_a)
    if args.compare:
        compare_builds(args.root, args.compare)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
