"""Generate guild_desk from labelled half-unit slices."""
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x, y, z = v.x, v.y, v.z
    for cx in (-7.5,7.5):
        for cy in (-4,4):
            v.box(cx-1,cx+1,cy-1,cy+1,0,11,"walnut","frame")
    v.box(-8.5,8.5,-5,-3.5,6,11,"oak","frame")
    v.box(3.5,8,-4,4.8,6,10.5,"oak","frame")
    v.box(5,6.5,4.5,5.5,7.6,8.6,"brass","frame")
    v.box(-9.5,9.5,-6,6,10.5,12,"honey","desk")
    v.box(-6,.7,-2.5,3.5,12,12.8,"seal","ledger")
    v.box(-5.7,.5,-2.2,3.3,12.8,13.3,"paper","ledger")
    v.box(-3.3,-2.8,-2.2,3.3,13.25,13.8,"walnut","ledger")
    ink=((x-5.1)**2+(y+2)**2<1.8)&(z>=12)&(z<14.5)
    quill=(abs(x-5.1-.36*(z-14))<.7)&(abs(y+2)<.65)&(z>=14)&(z<18)
    v.paint(ink,"iron","pen")
    v.paint(quill,"paper","pen")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
