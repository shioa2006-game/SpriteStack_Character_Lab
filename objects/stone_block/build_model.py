"""Generate stone_block from labelled half-unit slices."""
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    a,b=abs(x),abs(y)
    solid=(a<7)&(b<7)&(a+b<13.5)&(z>=0)&(z<8)
    v.paint(solid,"ash","stone")
    seams=((z%4<.5)&(a+b>7))|(((x+3*(z//4))%7<.5)&(b>6))|(((y+2*(z//4))%8<.5)&(a>6))
    v.finish(solid & seams,"joint")
    v.finish(solid & (z>7.4)&((x+.5*y+4)%12<.5),"wear")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
