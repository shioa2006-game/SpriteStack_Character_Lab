"""Bake the shared field goblin with this monster's materials."""
from monsters.biped import generate
from monsters.goblin.build_model import build, configure

if __name__ == "__main__":
    generate(__file__, "goblin_brute", build, configure)
