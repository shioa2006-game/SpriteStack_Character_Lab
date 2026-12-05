"""Generate field_fence from labelled half-unit slices."""
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    for cx in (-5.5,5.5):
        post=(abs(x-cx)<1.25)&(abs(y)<1.4)&(z>=0)&(z<11.5-.8*abs(x-cx))
        v.paint(post,"oak","posts")
        v.finish(post & (z<2),"moss")
    for h in (3.5,7.5):
        rail=(abs(x)<7.3)&(abs(y-1.35)<.85)&(abs(z-h-.07*x)<1.05)
        v.paint(rail,"honey","rails")
        v.finish(rail & (abs(abs(x)-5.5)<.5)&(y>1.5),"iron")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
