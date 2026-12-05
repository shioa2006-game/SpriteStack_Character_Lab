from pathlib import Path
from spritestack.character import read_json

HERE = Path(__file__).resolve().parent
ORDER = read_json(HERE/"order.json")
BATCHES = ("01-adventurers","02-enemies","03-objects","04-npcs","05-bosses","06-outdoor","07-guildhall")
ASSETS = {a["asset_id"]: a for a in ORDER["assets"]}


def clips(asset):
    return [mode for modes in asset["work"].values() for mode in modes]


def scale(asset):
    return ORDER["bake_scale_by_size"].get(asset["size"],ORDER["bake_scale_default"])


def gain(asset):
    return ORDER["source_z_to_model_by_asset"].get(asset["asset_id"],ORDER["source_z_to_model_default"])
