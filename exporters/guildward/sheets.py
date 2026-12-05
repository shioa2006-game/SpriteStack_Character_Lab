"""Trace a posed actor at each true camera yaw. Pack trimmed views around their shared origin."""
from dataclasses import replace
from itertools import product
from types import SimpleNamespace
import hashlib

import numpy as np
from PIL import Image

from spritestack.bake import require_margin
from spritestack.render import Renderer, normals
from .profile import DIRECTIONS, GRID_Z, camera, project


def render(model, volume, parts, grid, tracked, markers, fine=None, *, shade_frame=None):
    # Bound every ray and pixel using the occupied source volume, including overhanging equipment.
    indices = np.argwhere(volume)[:, ::-1]
    limits = np.stack((indices.min(0), indices.max(0) + 1), axis=1)
    corners = grid.origin + np.array(list(product(*limits))) * grid.spacing
    scaled = replace(grid, origin=grid.origin*[1, 1, GRID_Z], spacing=grid.spacing*[1, 1, GRID_Z])
    surface = normals(volume, scaled)
    view = model.config["view"]
    frames, samples = [], {}
    for direction, yaw in DIRECTIONS.items():
        xy = project(corners, direction)
        low = np.floor(xy.min(0)).astype(int) - 3
        size = int(max(np.ceil(xy.max(0)) - low)) + 4
        cfg = dict(view, neutral_cell=size, camera=camera((-low).tolist()))
        renderer = Renderer(SimpleNamespace(config={"view": cfg}, palette=model.palette,
                                             shade_groups=model.shade_groups))
        theta, pitch = np.radians([yaw, cfg["camera"]["pitch_deg"]])
        eye = np.array([-np.sin(theta)*np.cos(pitch), np.cos(theta)*np.cos(pitch), np.sin(pitch)])
        depth = (corners * [1, 1, GRID_Z]) @ eye
        rays = (np.ceil(depth.max()) + .5, np.floor(depth.min()) - .5, -.18)
        frame, materials, owners = renderer.render(volume, parts, scaled, yaw, size, rays, surface, fine)
        if shade_frame is not None:
            frame = shade_frame(frame, materials, owners)
        require_margin(frame, direction)
        box = frame.getbbox()
        frames.append((frame.crop(box), (low + box[:2]).tolist()))
        visible = {name: int(np.count_nonzero(owners == owner)) for name, owner in tracked.items()}
        nearest = {}
        for name, (point, owner) in markers.items():
            pixels = np.argwhere(owners == owner)[:, ::-1] + low + .5
            if len(pixels):
                delta = np.abs(pixels - project(point, direction)).max(axis=1)
                nearest[name] = round(float(delta.min()), 3)
            else:
                nearest[name] = None
        samples[direction] = dict(visible_px=visible, marker_to_visible_part_px=nearest)
    return frames, samples


def save_clip(folder, mode, meta, frames):
    moving = mode in meta.get("animations", {})
    layout = meta["animations"][mode] if moving else meta["neutral"]
    if len(frames) != (layout["columns"] if moving else 1) or any(len(row) != 8 for row in frames):
        raise ValueError(f"{folder.name}/{mode}: pose count differs from layout")
    offsets = [np.array(offset) for row in frames for _, offset in row]
    ends = [np.array(offset) + im.size for row in frames for im, offset in row]
    # Include the origin even for off-centre states such as the fallen column.
    lower = np.minimum(np.min(offsets, axis=0), 0) - 1
    upper = np.maximum(np.max(ends, axis=0), 1) + 1
    w, h = (upper - lower).tolist()
    anchor = (-lower).tolist()
    sheet = Image.new("RGBA", (w * (len(frames) if moving else 8), h * (8 if moving else 1)))
    for f, row in enumerate(frames):
        for d, (im, offset) in enumerate(row):
            x, y = (f, d) if moving else (d, 0)
            sheet.paste(im, tuple(np.array([x*w, y*h]) + offset - lower))
    layout.update(cell=[w, h], anchor=anchor, rgba_sha256=hashlib.sha256(sheet.tobytes()).hexdigest())
    meta.update(camera=camera(anchor), camera_yaw_deg=DIRECTIONS)
    sheet.save(folder / (mode + ".png"))
    return meta

