"""Export the neutral compass strip as an actual-size, rotating GIF preview."""

import argparse
import json
from pathlib import Path

from PIL import Image


def export(folder):
    layout = json.loads((folder / "metadata.json").read_bytes())["neutral"]
    width, height = layout["cell"]
    frames = []
    with Image.open(folder / "idle.png") as sheet:
        if sheet.size != (width * len(layout["directions"]), height):
            raise ValueError("expected one neutral row in compass order")
        for x in range(0, sheet.width, width):
            tile = sheet.crop((x, 0, x + width, height)).convert("RGBA")
            frame = Image.new("RGB", tile.size, "#a4ad9d")
            frame.paste(tile, mask=tile.getchannel("A"))
            frames.append(frame)
    frames[0].save(folder / "idle.gif", save_all=True, append_images=frames[1:],
                   duration=350, loop=0, disposal=1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory with idle.png and static metadata.json")
    export(parser.parse_args().folder)
