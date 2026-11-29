"""Check the held expression in the rendered breathing loop and contacts in its posed volumes."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor

from research.verify_character import face_contacts
from spritestack.character import load_character


def verify(manifest, out):
    character = load_character(manifest)
    quality = json.loads(manifest.with_name("quality.json").read_bytes())
    layout = json.loads((out / "metadata.json").read_bytes())["animations"]["breathe"]
    width, height = layout["cell"]
    count = layout["columns"]
    rules = {rule["label"]: rule for rule in quality["visibility"]}
    palette = {swatch["name"]: swatch for swatch in character.config["model"]["palette"]}
    with Image.open(out / "breathe.png") as sheet, Image.open(out / "breathe_part_ids.png") as ids:
        pixels = np.asarray(sheet.convert("RGB"))
        parts = np.asarray(ids)

    for check in quality["loop_visibility"]:
        if not check.get("stable_mask"):
            continue
        feature = check["feature"]
        rule = rules[feature]
        mask = np.zeros(parts.shape, dtype=bool)
        for material in rule["materials"]:
            for shade in ("shadow", "base", "light"):
                rgb = ImageColor.getrgb("#" + palette[material][shade])
                mask |= np.all(pixels == rgb, axis=-1)
        mask &= parts == character.parts[rule["part"]]
        for direction in check["rows"]:
            y = height * layout["rows"].index(direction)
            frames = np.split(mask[y:y+height], count, axis=1)
            if frames[0].shape != (height, width) or frames[0].sum() < check["min_px"]:
                raise ValueError(f"{direction}: missing {feature}")
            if any(not np.array_equal(frames[0], frame) for frame in frames[1:]):
                raise ValueError(f"{direction}: {feature} moves or blinks")
        print(f"{feature}: stable in {' / '.join(check['rows'])}")

    with np.load(out / "posed_part_ids.npz", allow_pickle=False) as volumes:
        for a, b in quality.get("contacts", []):
            for index in range(count):
                ids = volumes[f"breathe_{index:02}"]
                if not face_contacts(ids == character.parts[a], ids == character.parts[b]):
                    raise ValueError(f"F{index+1}: {a} separates from {b}")
            print(f"{a} and {b}: joined in all {count} poses")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    verify(args.character, args.out)
