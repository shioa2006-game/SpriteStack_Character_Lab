"""Render the west comparison at native timing and the eight-view WAFT pose plate."""

import argparse
from bisect import bisect_right
from itertools import accumulate, pairwise
from pathlib import Path

from PIL import Image, ImageDraw

from research.maren_slash.compare import load, paste_tile


FLOOR = "#afb9a7"
INK = "#283b39"


def compare(before, after, gif, poses):
    versions = [load(before), load(after)]
    old, new = (layout for _, layout in versions)
    for key in ("cell", "anchor"):
        if old[key] != new[key]:
            raise ValueError(f"Side-by-side cells require matching {key}")
    w, h = new["cell"]
    ends = [list(accumulate(layout["durations_ms"])) for _, layout in versions]
    bounds = sorted({0, *ends[0], *ends[1]})
    frames, delays = [], []
    for start, end in pairwise(bounds):
        frame = Image.new("RGB", (2 * w, h + 16), FLOOR)
        draw = ImageDraw.Draw(frame)
        draw.fontmode = "1"
        for i, name in enumerate(("Before", "After")):
            col = min(bisect_right(ends[i], start), len(ends[i]) - 1)
            draw.text((i * w + 4, 1), f"{name}  F{col + 1}", fill=INK)
            paste_tile(frame, versions[i], "W", col, i * w, 16)
        frames.append(frame)
        delays.append(end - start)
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=delays, loop=0, disposal=1)

    phases = ("catch air", "wind release", "follow through")
    plate = Image.new("RGB", (22 + w * len(new["rows"]), 16 + h * len(phases)), FLOOR)
    draw = ImageDraw.Draw(plate)
    for row, phase in enumerate(phases):
        col = new["phase_names"].index(phase)
        y = 16 + row * h
        draw.text((3, y + h // 2), f"F{col + 1}", fill=INK)
        for i, direction in enumerate(new["rows"]):
            x = 22 + i * w
            if row == 0:
                draw.text((x + w // 2, 8), direction, fill=INK, anchor="mm")
            paste_tile(plate, versions[1], direction, col, x, y)
    plate.save(poses)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "gif", "poses"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    compare(args.before, args.after, args.gif, args.poses)
