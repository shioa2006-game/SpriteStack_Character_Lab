"""Dan and Bolo use the same quarry-worker model and breathing pose."""
from characters.miner.build_model import build
from characters.resident_variant import variant_cli


if __name__ == "__main__":
    variant_cli(__file__, "miner", build)
