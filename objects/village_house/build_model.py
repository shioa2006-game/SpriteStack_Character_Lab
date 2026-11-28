import numpy as np
from objects.guild_joinery import Joinery
from objects.volume import model_cli


def build(spec):
    v = Joinery(spec)
    x,y,z = v.x,v.y,v.z
    b = v.box
    half_width, front = (size / 2 for size in spec["geometry"]["lower_wall_size_xy"])
    b(-half_width, half_width, -front, front, 0, 3, "stone", "cottage")
    b(-half_width, half_width, -front, front, 3, 38, "lime", "cottage")
    for sx in (-half_width + .5, half_width - .5):
        for sy in (-front + .5, front - .5):
            b(sx-1, sx+1, sy-1, sy+1, 2, 39, "beam", "cottage")
    b(-half_width-.5, half_width+.5, -front-.5, front+.5, 36, 38, "beam", "cottage")
    gable = (abs(x)<11) & (abs(y)<9.5) & (z>=38) & (z<54-abs(x)*1.1)
    v.paint(gable,"lime","cottage")
    v.finish(gable & ((abs(x)<.7)|(abs(abs(x)-(z-37)*.72)<.65)),"oak")
    # Split oak door, dressed jambs and flush stone threshold.
    b(-6.5, 6, front-.5, front+.5, .5, 36, "beam", "door")
    panel = b(-5.5, 5, front+.5, front+1, 1, 34.5, "oak", "door")
    v.finish(panel & (abs((x+5)%3-.25)<.3),"trim")
    b(-5, 1, front+1, front+1.5, 5, 6, "beam", "door")
    b(1.5, 3, front+1, front+1.5, 11, 12.5, "glass", "door")
    v.paint((abs(x+.5)+abs(z-26)<2.7)&(y>=front+1)&(y<front+1.5),"glass","door")
    b(-6.5, 5.5, front-.5, front+2, 0, 1, "stone", "door")
    for sx in (-half_width, half_width):
        b(sx-.5,sx+.5,-4,4,13,23,"beam","cottage")
        b(sx-.75,sx+.75,-3,3,14,22,"glass","cottage")
        b(sx-1,sx+1,-.5,.5,13,23,"oak","cottage")
    roofline=54.5-abs(x)*1.08
    roof=(abs(x)<14.5)&(abs(y)<12.5)&(z>=roofline-1.6)&(z<roofline+1.2)
    v.paint(roof,"slate","roof")
    row=np.floor(abs(x)/3.5)
    v.finish(roof & ((row+np.floor((y+row*2)/5))%3==0),"clay")
    v.finish(roof & (abs(x)%3.5<.55),"slate")
    b(-1,1,-13,13,53.5,55.5,"clay","roof")
    b(4,7,-5,-1.5,47,56,"stone","roof")
    b(3.5,7.5,-5.5,-1,55.5,57,"clay","roof")
    return v


if __name__ == "__main__":
    model_cli(__file__, build)
