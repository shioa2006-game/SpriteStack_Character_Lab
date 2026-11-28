"""Bake outdoor landmarks and pass mechanisms with the established two cameras."""
import argparse
from pathlib import Path
from research.chapter1.export import export

IDS = ("roadside_tree", "covered_wagon", "village_house", "rice_granary",
       "snowball", "hanging_icicle", "wind_chime", "hook_lever", "ice_pillar", "village_windmill")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="+", choices=IDS, default=IDS)
    args = parser.parse_args()
    export(args.out, args.only)
