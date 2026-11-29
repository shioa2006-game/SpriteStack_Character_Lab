"""Check any biped character's walk bake: layout, contact, items, cloth and hair.

Run it on the output of
    python -m spritestack --character <character.json> --modes walk --out <dir>
The checks are the same for every character. The thresholds that differ per
character live in the "walk" section of the quality file next to character.json
(default: quality.json); see README.md. Results use the statuses of
research.verify_character: PASS, WARNING, FAIL and SKIP. The exit code is 1 when
any check FAILs.

walk.head (when character.json has it) checks that the head moves, stays on the
neck and keeps its face features in every frame. Technical checks only. Whether the walk looks natural is judged on the GIFs.
"""

import argparse
from dataclasses import replace
import json
from pathlib import Path

import numpy as np
from PIL import Image

from research.verify_character import DIRECTIONS, Report, components, face_contacts, resolve
from spritestack.character import load_character
from spritestack.render import Renderer, reslice
from spritestack.rig import Biped, transform
from spritestack.secondary import Secondary


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def frames_of(sheet, cell, rows, columns):
    return [[sheet.crop((c * cell, r * cell, (c + 1) * cell, (r + 1) * cell)) for c in range(columns)]
            for r in range(rows)]


def check_layout(report, character, out, meta, rig):
    view = character.config["view"]
    walk = meta["animations"].get("walk")
    if walk is None:
        report.add("walk.layout", "FAIL", "metadata.json has no walk animation")
        return None
    cell = character.config["walk"]["cell"]
    count = len(rig.walk_clip["poses"])
    expected = {"rows": list(view["directions"]), "columns": count, "cell": [cell, cell],
                "anchor": [a + (cell - view["neutral_cell"]) // 2 for a in view["camera"]["base_pivot"]],
                "fps": rig.walk_clip["fps"], "loop": True}
    wrong = {key: walk.get(key) for key, value in expected.items() if walk.get(key) != value}
    with Image.open(out / "walk.png") as image:
        sheet = image.convert("RGBA") if image.mode == "RGBA" else None
        size = image.size
    if wrong or sheet is None or size != (count * cell, len(DIRECTIONS) * cell) or expected["rows"] != DIRECTIONS:
        report.add("walk.layout", "FAIL", "walk sheet layout differs from the contract",
                   wrong=wrong, size=size, rgba=sheet is not None)
        return None
    frames = frames_of(sheet, cell, len(DIRECTIONS), count)
    alpha_ok = all(set(np.unique(np.asarray(f)[..., 3])) <= {0, 255} for row in frames for f in row)
    margins = [min(f.getbbox()[0], f.getbbox()[1], cell - f.getbbox()[2], cell - f.getbbox()[3])
               for row in frames for f in row]
    distinct = [len({f.tobytes() for f in row}) for row in frames]
    ok = alpha_ok and min(margins) >= 1 and all(d == count for d in distinct)
    report.add("walk.layout", "PASS" if ok else "FAIL",
               f"{len(DIRECTIONS)} directions x {count} frames of {cell}x{cell}, anchor {expected['anchor']}, "
               f"{expected['fps']} fps, loop; binary alpha, margin >= {min(margins)} px, distinct frames per row",
               distinct_frames=distinct, minimum_margin_px=min(margins), binary_alpha=alpha_ok)
    return frames


def check_idle(report, out, published):
    if published is None or not (published / "idle.png").exists():
        report.add("walk.idle_kept", "SKIP", "no published idle.png to compare with")
        return
    with Image.open(out / "idle.png") as baked, Image.open(published / "idle.png") as kept:
        same = baked.size == kept.size and baked.convert("RGBA").tobytes() == kept.convert("RGBA").tobytes()
    report.add("walk.idle_kept", "PASS" if same else "FAIL",
               "idle.png of the walk bake has the same decoded RGBA as the published idle sheet" if same
               else "idle.png differs from the published idle sheet")


def check_contact(report, character, rig, joints, poses):
    clip = rig.walk_clip
    grid = character.posed_grid
    step = clip["forward_each_frame"]
    drift, sole_z, problems = {}, {}, []
    for side, stance in clip["contact"]["inclusive_stance_cyclic"].items():
        marker = clip["contact"]["sole_markers"][side]
        world = np.array([joints[i][marker] for i in stance])
        world[:, 1] += step * np.arange(len(stance))
        drift[side] = float(np.max(np.linalg.norm(world - world[0], axis=1)))
        soles = []
        for index in range(len(joints)):
            ids = poses[f"walk_{index:02}"]
            layer = np.where(ids == character.parts["boot_" + side])[0].min()
            soles.append(float(grid.origin[2] + layer * grid.spacing[2]))
        sole_z[side] = soles
        if drift[side] >= 1e-6 or any(abs(world[:, 2]) >= 1e-6):
            problems.append(f"{side} stance marker slides")
        if any((z != 0) if i in stance else (z <= 0) for i, z in enumerate(soles)):
            problems.append(f"{side} boot is off the ground in stance or touches it in swing")
    report.add("walk.contact", "FAIL" if problems else "PASS",
               "; ".join(problems) or f"stance sole markers move with the ground ({step:.3g} model units per "
               "frame, drift 0); boots touch z = 0 only in stance",
               drift=drift, boot_sole_z=sole_z)


def check_ground(report, character, quality, poses, measurements):
    grid = character.posed_grid
    lowest = []
    for index in range(len([k for k in poses.files if k.startswith("walk_")])):
        ids = poses[f"walk_{index:02}"]
        lowest.append(float(grid.origin[2] + np.where(ids > 0)[0].min() * grid.spacing[2]))
    floors = quality.get("lowest_z_at_least", {})
    measured = {label: [measurements["vol_ground"][f"walk_{i:02}"][label] for i in range(len(lowest))]
                for label in floors}
    below = {label: values for label, values in measured.items() if min(values) < floors[label]}
    ok = min(lowest) >= 0 and not below
    report.add("walk.ground", "PASS" if ok else "FAIL",
               f"nothing below z = 0 in any frame; item floors {floors or 'none'} held" if ok
               else "a voxel or an item goes below its floor", lowest_voxel_z=lowest, items=measured)


def check_parts(report, character, poses, quality):
    rest = {name: int((poses["rest_00"] == part_id).sum()) for name, part_id in character.parts.items()}
    worst, missing = {}, []
    for key in sorted(k for k in poses.files if k.startswith("walk_")):
        ids = poses[key]
        for name, part_id in character.parts.items():
            ratio = int((ids == part_id).sum()) / rest[name]
            worst[name] = min(worst.get(name, 9), ratio)
    limit = quality.get("part_voxel_ratio_at_least", .8)
    low = {name: round(ratio, 3) for name, ratio in worst.items() if ratio < limit}
    report.add("walk.parts", "FAIL" if low else "PASS",
               f"every part keeps at least {limit:.0%} of its posed rest voxel count in every frame" if not low
               else f"parts lost voxels: {low}", lowest_ratio={k: round(v, 3) for k, v in worst.items()})


def check_items(report, character, joints, poses):
    attachments = character.config["rig"]["attachments"]
    rest = Biped(character).rest
    contacts, problems = {}, []
    for item, attachment in attachments.items():
        hand, marker = attachment["hand"], attachment["marker"]
        length = np.linalg.norm(rest[marker] - rest[hand])
        counts = []
        for index, frame in enumerate(joints):
            if abs(np.linalg.norm(np.subtract(frame[marker], frame[hand])) - length) >= 1e-6:
                problems.append(f"{item} marker moves against {hand} in frame {index}")
            ids = poses[f"walk_{index:02}"]
            gear, held = ids == character.parts[item], ids == character.parts[hand]
            counts.append(face_contacts(gear, held))
            side = np.sign(np.mean(np.argwhere(gear)[:, 2]) * character.posed_grid.spacing[0]
                           + character.posed_grid.origin[0])
            if side != (-1 if hand == "hand_R" else 1):
                problems.append(f"{item} crosses to the other side in frame {index}")
        contacts[item] = min(counts)
        if min(counts) == 0:
            problems.append(f"{item} loses contact with {hand}")
    report.add("walk.items", "FAIL" if problems else "PASS",
               "; ".join(problems) or "held items keep their marker distance, touch their hand in every "
               "frame and stay on the hand's side", minimum_face_contacts=contacts)


def check_arm_phase(report, rig, joints, quality):
    """Each arm swings against the same-side leg: hand forward while that foot is back."""
    rule = quality.get("arm_swing", "contralateral")
    if rule == "none":
        report.add("walk.arm_phase", "SKIP", "the quality file does not check the arm phase")
        return
    phases = {}
    for side, other in (("R", "L"), ("L", "R")):
        hand = np.array([frame["hand_" + side][1] for frame in joints])
        ankle = np.array([frame["ankle_" + other][1] for frame in joints])
        if np.ptp(hand) < 1e-6:
            phases[side] = None
            continue
        phases[side] = float(np.corrcoef(hand, ankle)[0, 1])
    wrong = [side for side, value in phases.items() if value is not None and value <= .5]
    report.add("walk.arm_phase", "FAIL" if wrong else "PASS",
               f"hands move with the opposite foot (correlation {phases})" if not wrong
               else f"{wrong} hand swings with its own foot (correlation {phases})",
               correlation_with_opposite_ankle=phases)


def check_fragments(report, poses, quality):
    limit = quality.get("max_fragment_voxels", 2)
    largest = []
    for key in sorted(k for k in poses.files if k.startswith("walk_")):
        pieces = components(poses[key] > 0)
        largest.append(int(pieces[1].sum()) if len(pieces) > 1 else 0)
    report.add("walk.fragments", "PASS" if max(largest) <= limit else "FAIL",
               f"largest piece detached from the body: {max(largest)} voxels (limit {limit})",
               per_frame=largest)


def check_anchor(report, character, out, frames, poses, quality):
    """Boots are drawn where the camera puts their soles, and the figure does not drift.

    The stance sole stays on the ground, so a foot that steps towards the camera is
    drawn lower than in idle. The check projects the boot voxels on the ground layer
    with the bake's camera and compares the lowest boot row of the part atlas with it.
    """
    view = character.config["view"]
    camera = view["camera"]
    grid = character.posed_grid
    cell = character.config["walk"]["cell"]
    pivot_y = camera["base_pivot"][1] + (cell - view["neutral_cell"]) // 2
    pitch = np.radians(camera["pitch_deg"])
    boots = [character.parts["boot_R"], character.parts["boot_L"]]
    stance = character.motions["walk"]["contact"]["inclusive_stance_cyclic"]
    ground_layer = int(round(-grid.origin[2] / grid.spacing[2]))
    with Image.open(out / "walk_part_ids.png") as image:
        atlas = np.asarray(image)
    offsets, drift, occluded = {}, {}, []
    limit_x = quality.get("max_center_drift_px", 3)
    for row, (direction, yaw) in enumerate(view["directions"].items()):
        theta = np.radians(yaw)
        forward = np.array([-np.sin(theta), np.cos(theta), 0])
        up = -forward * np.sin(pitch) + np.array([0, 0, 1]) * np.cos(pitch)
        offsets[direction], centres = [], []
        for index, frame in enumerate(frames[row]):
            ids = poses[f"walk_{index:02}"]
            soles = np.argwhere(np.isin(ids[ground_layer], boots))
            centers = np.column_stack([grid.origin[0] + (soles[:, 1] + .5) * grid.spacing[0],
                                       grid.origin[1] + (soles[:, 0] + .5) * grid.spacing[1],
                                       np.full(len(soles), grid.origin[2] + (ground_layer + .5) * grid.spacing[2])])
            expected = int(np.floor(pivot_y - (centers @ up).min() * camera["pixels_per_unit"]))
            tile = atlas[row * cell:(row + 1) * cell, index * cell:(index + 1) * cell]
            # A wide stance can put the raised, nearer foot lower on screen than
            # the planted far foot. Measure the same support used by the 3-D sole.
            visible_boots = ([character.parts["boot_"+s] for s in stance if index in stance[s]]
                             if quality.get("anchor_reference") == "support" else boots)
            drawn = np.where(np.isin(tile, visible_boots).any(axis=1))[0]
            if not len(drawn) and quality.get("anchor_reference") == "support":
                # A raised near foot or a low fist may completely hide the far
                # support. Its isolated projection must lie behind opaque parts.
                mask = np.isin(ids, visible_boots).astype(np.uint8)
                solo = Renderer(character).render(mask, ids, grid, yaw, cell, view["posed_rays"]) > 0
                if solo.any() and np.all(tile[solo] != 0):
                    drawn = np.flatnonzero(solo.any(axis=1))
                    occluded.append((direction,index))
            offsets[direction].append(int(drawn.max() - expected) if len(drawn) else None)
            centres.append(np.argwhere(np.asarray(frame)[..., 3] > 0)[:, 1].mean())
        drift[direction] = round(float(np.ptp(centres)), 2)
    values = [v for row in offsets.values() for v in row]
    worst = max(abs(v) for v in values if v is not None)
    ok = None not in values and worst <= 1 and max(drift.values()) <= limit_x
    report.add("walk.anchor", "PASS" if ok else "FAIL",
               f"lowest boot row within {worst} px of the projected sole in every frame; horizontal centre "
               f"moves {max(drift.values())} px at most (limit {limit_x})",
               boot_row_minus_projected_sole_px=offsets, centre_range_px=drift, occluded_support=occluded)


def check_visibility(report, character, measurements, quality):
    rules = quality.get("visibility_min_px", {})
    if not rules:
        report.add("walk.visibility", "SKIP", "no walk visibility rules in the quality file")
        return
    seen = measurements["visibility_px_full_solo"]["walk"]
    low = {}
    minimum = {}
    for label, threshold in rules.items():
        values = {key: item[label][0] for key, item in seen.items()}
        minimum[label] = min(values.values())
        under = sorted(key for key, value in values.items() if value < threshold)
        if under:
            low[label] = under
    report.add("walk.visibility", "FAIL" if low else "PASS",
               f"measured items stay visible in all 48 frames: {minimum} px at least (limits {rules})"
               if not low else f"items too small in {low}", minimum_px=minimum)


def check_secondary(report, character, rig, quality):
    regions = character.config["walk"].get("secondary", [])
    if not regions:
        report.add("walk.secondary", "SKIP", "character.json has no walk.secondary regions")
        return
    secondary = Secondary(character, rig.walk_clip, rig.rest)
    frames = [rig.pose("walk", index)[1] for index in range(len(rig.walk_clip["poses"]))]
    swings = [secondary._pendulum(region, frames) if region["kind"] == "pendulum" else None
              for region in secondary.regions]
    intrusion, angles = {}, {}
    for number, region in enumerate(secondary.regions):
        others = replace(character, parts={name: part_id for name, part_id in character.parts.items()
                                           if name != region["part"] and name not in character.config["rig"]["attachments"]})
        moved, rigid = [], []
        for index, transforms in enumerate(frames):
            occupied = reslice(others, transforms)[1] > 0
            swing = swings[number][index] if swings[number] else None
            for still, sink in ((False, moved), (True, rigid)):
                cells, _ = secondary.posed_cells(character, region, transforms, swing, rigid=still)
                cells = np.unique(cells, axis=0)
                sink.append(float(occupied[tuple(cells[:, ::-1].T)].mean()))
        intrusion[region["name"]] = {"rigid": round(max(rigid), 4), "secondary": round(max(moved), 4)}
        if swings[number]:
            values = [swing[2] for swing in swings[number]]
            angles[region["name"]] = [round(min(values), 2), round(max(values), 2), region["max_deg"]]
    slack = quality.get("intrusion_slack", .01)
    worse = {name: value for name, value in intrusion.items() if value["secondary"] > value["rigid"] + slack}
    report.add("walk.secondary.intrusion", "WARNING" if worse else "PASS",
               "moving cloth and hair do not enter other parts more than the rigid model does "
               f"(share of the region's posed cells inside other body parts, slack {slack})" if not worse
               else f"regions enter other parts more than rigid: {worse}", share_inside_other_parts=intrusion)
    still = {name: value for name, value in angles.items() if value[1] - value[0] < 1 and value[1] < 2}
    report.add("walk.secondary.motion", "WARNING" if still else "PASS",
               f"pendulum angles per region [min, max, max_deg] in degrees: {angles}" if not still
               else f"regions barely move: {still}", angles_deg=angles,
               moving_voxels=secondary.moving_count)


def check_head(report, character, rig, out, slices, poses, quality):
    """walk.head: the head moves in every direction, stays on the neck and keeps its face.

    Motion is read from the part atlas (the topmost head row of each frame). The neck
    offset is the distance between the head's neck point and the chest's neck joint.
    Face features are materials (by default "eyes") counted in a material ID render of
    the head alone, in every frame and direction: a feature that is drawn in some frames
    of a direction and missing in others flickers while the character walks. The head is
    rendered without the other parts, so an arm or a held item passing in front of the
    face is not counted; that is judged on the GIFs.
    """
    if rig.head is None:
        report.add("walk.head", "SKIP", "character.json has no walk.head; the older head is used")
        return
    rules = quality.get("head", {})
    view = character.config["view"]
    cell = character.config["walk"]["cell"]
    head_id = character.parts["head"]
    with Image.open(out / "walk_part_ids.png") as image:
        atlas = np.asarray(image)
    count = len(rig.walk_clip["poses"])
    tops = {}
    for row, direction in enumerate(view["directions"]):
        tops[direction] = []
        for index in range(count):
            tile = atlas[row * cell:(row + 1) * cell, index * cell:(index + 1) * cell]
            rows = np.where((tile == head_id).any(axis=1))[0]
            tops[direction].append(int(rows.min()) if len(rows) else None)
    still = [d for d, values in tops.items() if None in values or max(values) == min(values)]
    needed = rules.get("min_moving_directions", len(tops))
    report.add("walk.head.motion", "PASS" if len(tops) - len(still) >= needed else "WARNING",
               f"the head's top row moves in {len(tops) - len(still)} of {len(tops)} directions "
               f"(at least {needed})" + (f"; still in {still}" if still else ""), head_top_row=tops)

    offsets, rises = [], []
    for index in range(count):
        joints, transforms = rig.pose("walk", index)
        offset = transform(transforms["head"], rig.rest["neck"]) - joints["neck"]
        offsets.append(round(float(np.linalg.norm(offset)), 3))
        rises.append(round(float(offset[2]), 3))
    limit, rise_limit = rules.get("max_neck_offset", 1.5), rules.get("max_neck_rise", .5)
    ok = max(offsets) <= limit and max(rises) <= rise_limit
    report.add("walk.head.neck", "PASS" if ok else "FAIL",
               f"the head's neck point stays within {max(offsets)} units of the neck joint (limit {limit}) and "
               f"rises at most {max(rises)} above it (limit {rise_limit})",
               neck_offset_units=offsets, neck_rise_units=rises)

    names = [material["name"] for material in character.config["model"]["palette"]]
    features = rules.get("features", ["eyes"] if "eyes" in names else [])
    unknown = sorted(set(features) - set(names))
    if not features or unknown:
        report.add("walk.head.face", "SKIP" if not unknown else "FAIL",
                   "no face features to count" if not unknown else f"unknown feature materials {unknown}")
        return
    renderer = Renderer(character)
    parts = np.zeros(character.posed_grid.size_xyz[::-1], dtype=np.uint8)
    counts = {}
    for direction, yaw in view["directions"].items():
        counts[direction] = {}
        rendered = [renderer.render(np.where(poses[f"walk_{index:02}"] == head_id, slices[f"walk_{index:02}"], 0),
                                    parts, character.posed_grid, yaw, view["render_cell"], view["posed_rays"])
                    for index in range(count)]
        for feature in features:
            material = names.index(feature) + 1
            counts[direction][feature] = [int((ids == material).sum()) for ids in rendered]
    lost = {d: f for d, by in counts.items() for f, values in by.items() if min(values) == 0 < max(values)}
    flicker = {d: f for d, by in counts.items() for f, values in by.items() if 0 < min(values) < max(values)}
    status = "FAIL" if lost else "WARNING" if flicker else "PASS"
    report.add("walk.head.face", status,
               f"face features {features} of the head alone keep the same pixel count in all frames of each direction"
               if status == "PASS" else f"features vanish in some frames: {lost}; change size: {flicker}",
               feature_px=counts)


def check_published(report, out, meta, published):
    if published is None:
        report.add("walk.published", "SKIP", "no published folder in the quality file")
        return
    sheet, layout = published / "walk.png", published / "walk.json"
    if not sheet.exists() or not layout.exists():
        report.add("walk.published", "FAIL", f"walk.png or walk.json missing in {published}")
        return
    with Image.open(out / "walk.png") as a, Image.open(sheet) as b:
        same = a.size == b.size and a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes()
    same_json = read(layout) == {"animations": {"walk": meta["animations"]["walk"]}}
    report.add("walk.published", "PASS" if same and same_json else "FAIL",
               f"walk.png decoded RGBA and walk.json match {published}" if same and same_json
               else f"published walk differs: RGBA equal {same}, JSON equal {same_json}")


def verify(character_path, out, quality_path=None, published="quality"):
    character_path = Path(character_path).resolve()
    character = load_character(character_path)
    quality_path = Path(quality_path) if quality_path else character_path.with_name("quality.json")
    quality_all = read(quality_path) if quality_path.exists() else {}
    quality = quality_all.get("walk", {})
    if published == "quality":
        published = resolve(quality_path.parent, quality.get("published") or quality_all.get("published"))
    out = Path(out)
    report = Report()
    rig = Biped(character)
    meta, joints = read(out / "metadata.json"), read(out / "joints.json")["walk"]
    measurements = read(out / "measurements.json")
    frames = check_layout(report, character, out, meta, rig)
    check_idle(report, out, published)
    with np.load(out / "posed_part_ids.npz", allow_pickle=False) as poses:
        check_contact(report, character, rig, joints, poses)
        check_ground(report, character, quality, poses, measurements)
        check_parts(report, character, poses, quality)
        check_items(report, character, joints, poses)
        check_fragments(report, poses, quality)
        if frames:
            check_anchor(report, character, out, frames, poses, quality)
    check_arm_phase(report, rig, joints, quality)
    check_visibility(report, character, measurements, quality)
    check_secondary(report, character, rig, quality)
    with np.load(out / "posed_slices.npz", allow_pickle=False) as slices,             np.load(out / "posed_part_ids.npz", allow_pickle=False) as poses:
        check_head(report, character, rig, out, slices, poses, quality)
    check_published(report, out, meta, published)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--character", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="output of spritestack --modes walk")
    parser.add_argument("--quality", type=Path, help="quality file (default: quality.json next to character.json)")
    parser.add_argument("--no-published", action="store_true", help="skip the comparison with the published copy")
    parser.add_argument("--json", type=Path, help="also write the results as JSON")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    report = verify(args.character, args.out, args.quality, None if args.no_published else "quality")
    report.print(args.verbose)
    if args.json:
        args.json.write_text(json.dumps(report.to_json(), indent=2), encoding="utf-8")
    raise SystemExit(1 if report.failed() else 0)


if __name__ == "__main__":
    main()
