"""Resample only marked foreground swatches in the three panels of the private reference."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from characters.maren.extract_reference import tones


def sample(image, regions):
    with Image.open(image) as reference:
        if list(reference.size) != regions["size"]:
            raise ValueError("reference size differs from the annotated panels")
        rgb = np.asarray(reference.convert("RGB"))
    materials = {}
    for name, boxes in regions["regions"].items():
        pixels = np.concatenate([rgb[y0:y1, x0:x1].reshape(-1, 3) for x0, y0, x1, y1 in boxes])
        materials[name] = {**tones(pixels), "pixels": len(pixels)}
    return {"source_sha256": hashlib.sha256(image.read_bytes()).hexdigest(), "materials": materials}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    regions = json.loads(Path(__file__).with_name("reference_regions.json").read_bytes())
    args.out.write_text(json.dumps(sample(args.image, regions), indent=2) + "\n", encoding="utf-8")
