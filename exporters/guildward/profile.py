"""GUILDWARD Rendering Lab 0.1. Positions passed to project() are posed, source-space XYZ."""
from pathlib import Path
import math

import numpy as np

from objects.bake import DIRECTIONS
from research.objects01.game_projection import PROFILE, game_camera
from spritestack.character import read_json

ROOT = Path(__file__).resolve().parents[2]
SCALE = read_json(PROFILE)
TILE = SCALE["tile_model"]
STEP = SCALE["step_model"]
PITCH, DENSITY, GRID_Z = game_camera(SCALE, STEP)
PROJECTION = dict(id="gw30", pitch_deg=30, tile_model=TILE, step_model=STEP,
                  diagonal_tile_px=SCALE["legacy_tile_px"], step_px=SCALE["legacy_step_px"])
SPEC = "gw-render-lab/0.1"
ACTOR = ("idle", "breathe", "walk", "attack")
# Ordered by acceptance stage. Aliases are game IDs, sheet keys are SpriteStack IDs.
ORDER = {
    "wooden_crate": ("atlas", ["crate"], ("idle",)),
    "rico": ("biped", ["riko"], ACTOR),
    "gard": ("biped", ["gard"], ACTOR),
    "tobi": ("biped", ["tobi"], ACTOR),
    "wolf": ("quadruped", ["wolf"], ACTOR),
    "boulder": ("atlas", ["boulder"], ("idle", "roll")),
    "stone_pillar": ("atlas", ["pillar", "beam"], ("idle", "topple", "fallen", "beam")),
    "treasure_chest": ("atlas", ["chest"], ("idle", "opening", "open")),
}


def source_z(asset):
    return STEP / SCALE["legacy_source_units_per_step"].get(asset, STEP)


def project(xyz, direction, gain=1):
    x, y, z = np.asarray(xyz).T
    theta = math.radians(DIRECTIONS[direction])
    c, s = math.cos(theta), math.sin(theta)
    return np.array([DENSITY * (x*c + y*s), DENSITY * .5 * (-x*s + y*c) - gain*z]).T


def camera(anchor):
    return dict(pitch_deg=PROJECTION["pitch_deg"], pixels_per_unit=DENSITY, base_pivot=list(anchor))

