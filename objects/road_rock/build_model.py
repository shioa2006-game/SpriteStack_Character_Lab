"""Generate road_rock from labelled half-unit slices."""
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    for cx,cy,a,b,h in ((-.8,0,6.2,4.1,4.7),(4.7,1.6,2.7,2.1,2.25),(-4.3,-2.5,2.6,2.8,2.5)):
        rock=(((x-cx+.22*z)/a)**2+((y-cy)/b)**2+(z/h)**2<1)&(z>=0)
        v.paint(rock,"ash","stone")
        v.finish(rock & (z>h*.55)&(x+1.8*y<-.35),"sage")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
