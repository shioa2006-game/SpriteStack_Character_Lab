"""Generate the ice material of the quarry golem."""
from pathlib import Path
from monsters.golem.build_model import build, generate

if __name__=="__main__":
    generate(Path(__file__).parent)
